import os
import uuid
from pathlib import Path
from django.conf import settings
from django.db import models
from django.db.models.signals import post_delete
from django.core.validators import FileExtensionValidator,URLValidator,MinValueValidator,MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from encrypted_model_fields.fields import EncryptedCharField, EncryptedTextField, EncryptedIntegerField
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from pgvector.django import VectorField
from extractor.services.url_policy import normalize_base_url, validate_base_url
from extractor.services import deid_rules
from logging import getLogger

log = getLogger(__name__)

class FileTypeChoices(models.TextChoices):
    PDF = 'pdf', 'PDF'
    CSV = 'csv', 'CSV'
    EXCEL = 'excel', 'Excel'

class ProcessingStatusChoices(models.TextChoices):
    PENDING = 'pending', 'Pending'
    PROCESSING = 'processing', 'Processing'
    COMPLETED = 'completed', 'Completed'
    FAILED = 'failed', 'Failed'


class ModelTypeChoices(models.TextChoices):
    SYSTEM2 = 'system2', 'Traditional autoregressive LLM (System 2)'
    SYSTEM1 = 'system1', 'Decision model (System 1)'


class DeidNerEngineChoices(models.TextChoices):
    SPACY = 'spacy', 'spaCy (bundled)'
    HF = 'hf', 'HuggingFace model'


# Create your models here.

class ClientConfiguration(models.Model):
    '''
    A client configuration stores the necessary information such that Instructor can connect to the large language models.
    '''
    llm_model_name = models.CharField(max_length=100,help_text="Name of the LLM model to use")
    model_provider = models.CharField(max_length=100,help_text="Provider of the LLM model")
    model_api_key = EncryptedCharField(max_length=512,help_text="API key for the LLM model")
    model_api_key_expires = models.BooleanField(default=False,help_text="Whether the API key expires")
    model_api_key_validity = models.DateTimeField(null=True,blank=True,help_text="Validity date of the API key")
    model_api_refresh_key = EncryptedCharField(max_length=512,null=True,blank=True,help_text="Refresh key for the API key")
    model_base_url = models.CharField(max_length=255, validators=[URLValidator()])
    request_timeout = models.PositiveIntegerField(
        default=60,
        help_text="Seconds to wait for a single provider response before "
                  "failing. Small chat models are fine at 60; reasoning "
                  "models (gpt-oss, o-series, deepseek-r1) or large responses "
                  "may need 300-600.")
    context_size = models.PositiveIntegerField(
        default=8192,
        help_text="Total token budget shared by the prompt and the response. "
                  "Prompts estimated larger than this are refused before the "
                  "provider is called. Examples: 8192 for gemma/gpt-4o-mini "
                  "class models, 32768 for gpt-oss:120b or long documents. "
                  "For Ollama, this should match the server's num_ctx "
                  "(OLLAMA_CONTEXT_LENGTH) — it is a budget check here, it "
                  "does not change the server's window.")
    model_max_tokens = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Upper bound on response tokens sent to the provider. "
                  "Leave empty to let the model use its own default — "
                  "recommended unless you need to cap output for cost or "
                  "latency. Setting this too low causes truncated output "
                  "('output is incomplete due to a max_token length limit'). "
                  "Reasoning models spend part of the budget on hidden "
                  "thinking tokens, so use a higher value (e.g. 16384) "
                  "if you set one.")
    extraction_concurrency = models.PositiveIntegerField(
        default=1,
        help_text="How many per-table extraction calls to run in parallel. "
                  "Tables without a parent-child link run concurrently; a "
                  "child table always waits for its parent's records. "
                  "Raise to 4-8 for cloud APIs. Local Ollama mostly "
                  "serializes GPU work regardless, so 1-2 is usually fine there.")
    model_capabilities = models.JSONField(
        null=True, blank=True,
        help_text="Discovered model capabilities (reasoning support, context "
                  "length, vision, etc.) from the provider API. Populated "
                  "automatically when 'Discover Capabilities' is run.")
    reasoning_effort = models.CharField(
        max_length=50, blank=True, default='',
        help_text="Reasoning/thinking level to use during extraction. "
                  "Leave empty to use the model default. Available values "
                  "depend on the model (e.g. low/medium/high for OpenAI, "
                  "enabled/disabled for Ollama, budget for Anthropic).")
    model_type = models.CharField(
        max_length=12, choices=ModelTypeChoices.choices,
        default=ModelTypeChoices.SYSTEM2,
        help_text="Kind of model. System 2 = a traditional autoregressive "
                  "large language model (extraction, and the main "
                  "de-identification LLM). System 1 = a fast decision model "
                  "that judges short text snippets.")
    deid_local_certified = models.BooleanField(
        default=False,
        help_text="I certify this model runs locally (same machine or local "
                  "network) so patient text does not leave the local network. "
                  "This is the clearance that allows the model to be used in "
                  "text de-identification.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        self.model_base_url = validate_base_url(self.model_base_url, 'model base URL')
        if self.model_api_key_expires:
            errors = {}
            if not self.model_api_key_validity:
                errors['model_api_key_validity'] = 'Validity date is required when API key can expire.'
            if not self.model_api_refresh_key:
                errors['model_api_refresh_key'] = 'Refresh key is required when API key can expire.'
            if errors:
                raise ValidationError(errors)

        if self.deid_local_certified:
            from extractor.services.url_policy import (
                is_cloud_provider, is_local_endpoint)
            errors = {}
            if is_cloud_provider(self.model_provider):
                errors['model_provider'] = (
                    'A model certified for local de-identification cannot use '
                    'a cloud provider.')
            if not is_local_endpoint(self.model_base_url):
                errors['model_base_url'] = (
                    'A model certified for local de-identification must use a '
                    'local endpoint.')
            if errors:
                raise ValidationError(errors)

    def api_key_expired(self):
        """True when the key is marked as expiring and its validity date has passed."""
        return bool(self.model_api_key_expires and self.model_api_key_validity
                    and self.model_api_key_validity < timezone.now())

    def __str__(self):
        return self.llm_model_name

    class Meta:
        ordering = ['-created_at']


class TextDeidentificationPipelineConfig(models.Model):
    """One configurable text-deid pipeline.

    Always-on (not fields): Presidio + rule recognizers, and the date-shift
    algorithm. Per pipeline: NER engine, optional System-2 LLM pass, optional
    System-1 second-check, the date-shift range, and the editable rules/regex
    bundle.
    """
    name = models.CharField(max_length=200, unique=True, blank=True,
        help_text="Human-friendly label for this pipeline, shown in the "
                  "pipeline list. Leave blank to auto-generate one from the "
                  "chosen stages (e.g. 'stanford-deidentifier-base · "
                  "no-LLM · rules'). Must be unique across pipelines.")
    slug = models.SlugField(unique=True, blank=True, max_length=200,
        help_text="Stable unique technical id, auto-derived from the name.")

    ner_engine = models.CharField(max_length=12,
        choices=DeidNerEngineChoices.choices,
        default=DeidNerEngineChoices.SPACY,
        help_text="Which machine detects personal information in the text. "
                  "'spaCy (bundled)' uses the built-in detector and needs no "
                  "further setup. Choose 'HuggingFace model' to use a "
                  "specialized NER model instead — then fill in the model id "
                  "in the field below. The model runs locally; only the model "
                  "itself is downloaded from huggingface.co (on first use), "
                  "patient text never leaves this machine.")
    hf_model_id = models.CharField(max_length=255, blank=True,
        help_text="HuggingFace model id in the form 'owner/model-name' — the "
                  "last part of the model's URL on huggingface.co. It must be "
                  "a token-classification (NER) model, i.e. a model trained "
                  "to label words in text as names, dates, etc. Browse "
                  "options at https://huggingface.co/models?pipeline_tag=token-classification . "
                  "Recommended for clinical text: "
                  "StanfordAIMI/stanford-deidentifier-base (https://huggingface.co/StanfordAIMI/stanford-deidentifier-base) "
                  "or OpenMed/OpenMed-PII-SuperClinical-Large-434M-v1 "
                  "(https://huggingface.co/OpenMed/OpenMed-PII-SuperClinical-Large-434M-v1). "
                  "The model is downloaded automatically from huggingface.co "
                  "the first time the pipeline runs — you do not upload or "
                  "install anything. When you switch to a different model, "
                  "you must also update the 'HF label map' below to match "
                  "the new model's labels.")
    hf_token = EncryptedCharField(max_length=255, blank=True,
        help_text="Optional HuggingFace access token for THIS pipeline. "
                  "Recommended: leave blank and set HF_TOKEN once in the "
                  "environment file (.env) — it is used by every model "
                  "download in the app. Fill this only for a private/gated "
                  "model that needs a different token than the rest; it "
                  "takes precedence over the environment token for this "
                  "pipeline. Create a token at "
                  "https://huggingface.co/settings/tokens (a 'Read' token "
                  "is enough). Stored encrypted.")
    hf_label_map = models.JSONField(default=deid_rules.default_hf_label_map,
        blank=True,
        help_text="JSON that translates the NER model's own entity labels "
                  "into the privacy types this pipeline redacts. Keys are "
                  "the model's labels — find them on the model's page under "
                  "config.json, in the 'id2label' list (or the 'Labels' "
                  "table in the README). Values are the privacy types "
                  "(e.g. PERSON, DATE_TIME, ORGANIZATION, PHONE_NUMBER, "
                  "MEDICAL_RECORD_NUMBER). Any model label not listed here "
                  "is ignored, so when you change the model, check that all "
                  "its identifier labels are mapped. Pre-filled with the "
                  "mapping for StanfordAIMI/stanford-deidentifier-base.")
    hf_threshold = models.FloatField(default=0.20,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Confidence the NER model must reach before a match is "
                  "redacted (0 = redact everything the model suggests, 1 = "
                  "only its most certain matches). Lower = catches more but "
                  "redacts more by mistake; for de-identification the "
                  "recommended 0.20 favours over-redaction. Raise toward "
                  "0.5 if too much normal clinical text is being redacted.")

    system2_model = models.ForeignKey(
        'ClientConfiguration', null=True, blank=True, on_delete=models.PROTECT,
        related_name='deid_pipelines_s2',
        limit_choices_to=models.Q(model_type='system2',
                                  deid_local_certified=True),
        help_text="Optional large language model that runs on this machine or "
                  "your local network, to help catch personal details the main "
                  "detector misses. Only locally-cleared System-2 models from "
                  "'Client Configurations' are offered — cloud services are "
                  "not allowed. Leave empty to use only the main detector.")

    system_1_model_integration = models.BooleanField(default=False,
        help_text="Ask a fast second-check model to review each flagged item "
                  "before it is redacted, deciding redact or keep. Off "
                  "(default) uses the built-in rules instead, which is "
                  "faster.")
    system_1_model = models.ForeignKey(
        'ClientConfiguration', null=True, blank=True, on_delete=models.PROTECT,
        related_name='deid_pipelines_s1',
        limit_choices_to=models.Q(model_type='system1'),
        help_text="Which second-check model to use. Needed only when the "
                  "second-check option is on above — pick a System-1 model "
                  "from 'Client Configurations'. An external API endpoint is "
                  "allowed for these, but the model only ever sees a small "
                  "flagged passage, not the whole document.")
    system_1_threshold = models.FloatField(default=0.5,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="How confident the second-check model must be about a "
                  "flagged item before it is redacted (0-1). Default 0.5. "
                  "Lower = redact when uncertain; higher = keep items the "
                  "model is unsure about.")
    system_1_window = models.PositiveIntegerField(default=90,
        validators=[MinValueValidator(8)],
        help_text="How much surrounding text (characters on each side of the "
                  "flagged item) is shown to the second-check model so it can "
                  "judge context. Default 90; usually no need to change.")
    extractor_date_shift_range = models.PositiveIntegerField(
        default=90, null=True, blank=True,
        help_text="Each deidentified document's dates are moved by a random "
                  "offset within +/- this many days (kept consistent per "
                  "document so clinical timelines stay believable). 90 is a "
                  "good default; use a larger range (e.g. 180-365) if notes "
                  "reference long-term follow-up. Leave blank to use the "
                  "site-wide default (EXTRACTOR_DEID_DATE_SHIFT_RANGE).")
    rules = models.JSONField(default=deid_rules.default_rules, blank=True,
        help_text="JSON of the rules and regex patterns that decide what is "
                  "redacted versus kept (entity types to drop, clinical-term "
                  "allowlist, date-keep patterns, location rules). Valid JSON "
                  "is required or saving is refused. Ships with clinical "
                  "defaults — extend here to stop over-redaction of terms "
                  "your hospital uses (e.g. add a ward name to "
                  "'clinical_allowlist'). Edits apply to this pipeline only.")
    min_confidence = models.FloatField(default=0.35,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        help_text="Minimum confidence (0-1) an item must have before it is "
                  "redacted. Higher = stricter (fewer false redactions, more "
                  "misses). Lower = more thorough (more catches, more false "
                  "redactions).")

    is_default = models.BooleanField(default=False,
        help_text="Mark to make this the pipeline new files are deidentified "
                  "with. Only one pipeline may be the default — ticking this "
                  "while another is default is rejected until the other is "
                  "un-ticked.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_default', '-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['ner_engine', 'hf_model_id', 'system2_model',
                        'system_1_model', 'system_1_model_integration'],
                name='deid_pipeline_unique_identity'),
        ]

    def clean(self):
        super().clean()
        errors = {}
        if self.ner_engine == DeidNerEngineChoices.HF:
            if not (self.hf_model_id or '').strip():
                errors['hf_model_id'] = (
                    'Enter a HuggingFace model id - required for a '
                    'HuggingFace NER engine.')
        else:
            if (self.hf_model_id or '').strip():
                errors['hf_model_id'] = (
                    'Clear the HuggingFace model id; it is only used for a '
                    'HuggingFace NER engine.')
        if self.system_1_model_integration:
            if self.system_1_model_id is None:
                errors['system_1_model'] = (
                    'Choose a second-check (System-1) model, or switch the '
                    'second-check option off.')
        else:
            if self.system_1_model_id is not None:
                errors['system_1_model'] = (
                    'The second-check option is off, so a System-1 model '
                    'cannot be selected.')
        if self.system2_model_id is not None:
            from extractor.services.url_policy import (
                is_cloud_provider, is_local_endpoint)
            s2 = self.system2_model
            problems = []
            if s2.model_type != ModelTypeChoices.SYSTEM2:
                problems.append('it is not a System-2 model')
            if is_cloud_provider(s2.model_provider):
                problems.append('a cloud provider is not allowed')
            if not is_local_endpoint(s2.model_base_url):
                problems.append('its endpoint is not local')
            if not s2.deid_local_certified:
                problems.append('local execution is not certified')
            if problems:
                errors['system2_model'] = (
                    f"'{s2.llm_model_name}' cannot be used for the local-LLM "
                    f"pass: " + ', '.join(problems) + '.')
        if self.is_default and TextDeidentificationPipelineConfig.objects.exclude(
                pk=self.pk).filter(is_default=True).exists():
            errors['is_default'] = (
                'Another pipeline is already the default. Unset its '
                '"default" flag first.')
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not (self.name or '').strip():
            self.name = self._generate_name()
        if not (self.slug or '').strip():
            from django.utils.text import slugify
            base = slugify(self.name) or 'pipeline'
            slug, i = base, 2
            while TextDeidentificationPipelineConfig.objects.filter(
                    slug=slug).exclude(pk=self.pk).exists():
                slug, i = f'{base}-{i}', i + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def _generate_name(self):
        ner = ('spaCy' if self.ner_engine == DeidNerEngineChoices.SPACY
               else (self.hf_model_id or 'HF model').split('/')[-1])
        s2 = (self.system2_model.llm_model_name
              if self.system2_model_id else 'no-LLM')
        s1 = ('second-check' if self.system_1_model_integration else 'rules')
        base = ' · '.join([ner, s2, s1])
        i = 2
        while TextDeidentificationPipelineConfig.objects.filter(
                name=base).exclude(pk=self.pk).exists():
            base, i = f'{base} ({i})', i + 1
        return base

    @property
    def display_name(self):
        return self.name or (f'Pipeline {self.pk}' if self.pk else 'New pipeline')

    def __str__(self):
        return self.display_name


class PdfConversionMethod(models.Model):
    '''
    A selectable PDF -> Markdown conversion method.

    The catalog lives in the DB (not settings) so the default method is
    chosen from the UI and persists for future workflows. `code` is the
    technical key that binds a row to its implementation in
    extractor.services.pdf_converters (the registry); `config` carries
    engine-specific parameters (e.g. {'tier': 'basic'} for MinerU).
    Adding a new engine = new registry function + new row (optionally
    seeded by a data migration) — no changes to callers.
    '''
    code = models.CharField(max_length=50, unique=True,
        help_text="Technical id matching the converter registry, e.g. "
                  "'markitdown' or 'mineru_basic'. Do not change once in "
                  "use — processed-file rows reference it.")
    name = models.CharField(max_length=100, help_text="Display label shown in the UI, e.g. 'MinerU (Basic)'.")
    description = models.TextField(blank=True,
        help_text="Short note shown in the method picker about what this "
                  "engine is good at and any setup it needs.")
    is_default = models.BooleanField(default=False,
        help_text="Method new PDF uploads are converted with. Only one "
                  "method may be the default.")
    is_enabled = models.BooleanField(default=True,
        help_text="Disabled methods are hidden from pickers; existing "
                  "processed files keep their method label.")
    config = models.JSONField(default=dict, blank=True,
        help_text="Engine-specific parameters, e.g. {'tier': 'basic'} for "
                  "MinerU. Unknown keys are ignored by other engines.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['is_default', 'code']

    def clean(self):
        super().clean()
        if self.is_default and PdfConversionMethod.objects.exclude(
                pk=self.pk).filter(is_default=True).exists():
            raise ValidationError({'is_default':
                'Another conversion method is already the default. '
                'Unset its "default" flag first.'})

    @property
    def engine_code(self):
        """Registry key, derived from code: 'mineru_basic' -> 'mineru'.
        The first hyphen-free token family selects the implementation;
        the suffix (tier/variant) is engine configuration, not a new
        implementation."""
        return self.code.split('_')[0]

    def __str__(self):
        return f"{self.name} (default)" if self.is_default else self.name


def file_upload_path(instance, filename):
    '''
    Store uploads under an opaque generated name so the original filename
    (which may contain patient identifiers) never reaches disk or logs.
    '''
    ext = os.path.splitext(filename)[1].lower()
    return f'uploads/{uuid.uuid4().hex}{ext}'


class FileUpload(models.Model):
    '''
    This model stores information about uploaded files from which data will be extracted. This file text will be provided to the instructor as a structured data input after processing. Note that for some formats the file itself will be provided.
    '''
    file = models.FileField(upload_to=file_upload_path, validators=[FileExtensionValidator(['pdf', 'csv', 'xlsx'])])
    original_filename = models.CharField(max_length=512, blank=True, help_text="Filename as uploaded; stored for display only.")
    file_type = models.CharField(max_length=100, choices=FileTypeChoices.choices, blank=True)
    file_size = models.BigIntegerField(null=True, blank=True, help_text="Size of the uploaded file in bytes (snapshot at upload time).")
    patient_id = models.ForeignKey('client_app.Patient', on_delete=models.CASCADE, null=True, blank=True, help_text="Please select the patient for whose data is being extracted.")
    # CSV row pipeline: one row = one patient document. The user names the
    # column that holds the patient id (exact-matched to client_app.Patient);
    # optionally picks the response model to auto-extract against, and whether
    # deidentification review is required before extraction (optional).
    csv_patient_id_column = models.CharField(max_length=255, blank=True, help_text="CSV header name of the column holding the patient id (exact match).")
    csv_response_model = models.ForeignKey('ResponseModel', null=True, blank=True, on_delete=models.SET_NULL, related_name='csv_uploads', help_text="Response model to auto-extract each CSV row against (empty = deid only, extract later).")
    csv_deid_review_required = models.BooleanField(default=False, help_text="Require manual deidentification review before extracting CSV rows (optional; default off).")
    csv_auto_extract = models.BooleanField(default=False, help_text="Automatically run the two-stage LLM extraction (mining -> extraction) for each row without the manual approval clicks; the extracted-data review remains manual.")
    csv_unmatched_rows = models.JSONField(default=list, blank=True, help_text="CSV rows whose patient id had no exact match: [{'row': 3, 'value': 'P-999'}].")
    conversion_method = models.ForeignKey('PdfConversionMethod', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='file_uploads',
        help_text="PDF -> Markdown conversion method chosen for this upload "
                  "(PDF uploads only). Empty = use the site default.")
    processing_status = models.CharField(max_length=100, choices=ProcessingStatusChoices.choices, default=ProcessingStatusChoices.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    EXTENSION_TO_FILE_TYPE = {
        '.pdf': FileTypeChoices.PDF,
        '.csv': FileTypeChoices.CSV,
        '.xlsx': FileTypeChoices.EXCEL,
    }

    def save(self, *args, **kwargs):
        '''
        This is a function that will automatically extract the extension from the file name and save it.
        '''
        if self.file:
            ext = os.path.splitext(self.file.name)[1].lower()
            file_type = self.EXTENSION_TO_FILE_TYPE.get(ext)
            self.file_type = file_type
            if not self.original_filename:
                self.original_filename = os.path.basename(self.file.name)
            # Snapshot the size so we never have to hit the filesystem just
            # to render the list page. Degrades gracefully (stays null) when
            # the file isn't present on disk (rows loaded from the DB, or
            # fixtures that reference a name without a physical file).
            if not self.file_size:
                try:
                    size = self.file.size
                except (OSError, ValueError, AttributeError):
                    size = None
                if size is not None:
                    self.file_size = size
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        '''
        Override delete to remove the physical file from disk when the model instance is deleted.
        '''
        if self.file:
            if os.path.isfile(self.file.path):
                os.remove(self.file.path)
                log.info(f"Deleted file from disk for upload {self.id}")
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.original_filename or self.file.name

    class Meta:
        ordering = ['-created_at']

class ProcessedText(models.Model):
    '''
    This model stores information about processed file from an uploaded text file.
    '''
    file_upload = models.ForeignKey(FileUpload, on_delete=models.CASCADE)
    processed_file_path = models.CharField(max_length=512, null=True, blank=True)
    structured_file_path = models.CharField(max_length=512, null=True, blank=True,
        help_text="Lossless structured sidecar (DoclingDocument / MinerU middle JSON / PyMuPDF layout JSON) saved alongside processed_file_path when the conversion engine produces one; null for text-only engines such as MarkItDown.")
    processed_by_user = models.ForeignKey('auth.User', on_delete=models.CASCADE, null=True, blank=True, help_text="The user who processed this file.")
    source_sheet = models.CharField(max_length=255, blank=True, help_text="Worksheet name when derived from an Excel workbook; 'row-NNNN' for CSV row documents.")
    patient_id = models.ForeignKey('client_app.Patient', null=True, blank=True, on_delete=models.SET_NULL, related_name='processed_texts', help_text="Patient this document belongs to. Set per-row for CSV row documents (exact match on the patient-id column); falls back to the upload's patient for whole-file documents.")
    content_length = models.IntegerField(default=0, help_text="Length of the extracted text content in characters.")
    processing_warning = models.CharField(max_length=255, blank=True, help_text="Non-fatal processing caveat, e.g. 'no_text' or 'encoding_fallback'.")
    version = models.IntegerField(default=1, help_text="Processing version; increments on reprocessing.")
    is_source_alias = models.BooleanField(default=False, help_text="True when this row points at the original upload rather than a derived file.")
    ocr_applied = models.BooleanField(default=False, help_text="True when this version's text was produced by OCR rather than direct text extraction.")
    conversion_method = models.ForeignKey('PdfConversionMethod', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='processed_texts',
        help_text="The conversion method that produced this version "
                  "(PDF versions only); mirrors the deid_pipeline snapshot "
                  "pattern so downstream workflows know the provenance.")
    deidentified = models.BooleanField(default=False, help_text="True when this version's content was produced by the deidentification pipeline.")
    deidentified_source = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='deid_derivatives', help_text="The ProcessedText version this deidentified version was derived from.")
    deid_engine = models.CharField(max_length=20, blank=True, help_text="'full' (all recognizers incl. HF model), 'degraded' (spaCy+rules only) or 'llm' (rule-based recognizers + local LLM NER).")
    deid_model = models.CharField(max_length=255, blank=True, help_text="HF NER model used for this run (empty in degraded mode).")
    deid_entities = models.JSONField(default=dict, blank=True, help_text="Detected-entity counts by type, e.g. {'PERSON': 4, 'DATE_TIME': 12}.")
    deid_csv_columns_flagged = models.JSONField(default=list, blank=True, help_text="CSV headers mapped to PHI types by the column-map pass (CSV inputs only).")
    deid_map = models.JSONField(default=list, blank=True, help_text="Replacement map for review: [{tag, type, original, count}] — lets a reviewer see and restore what each tag replaced.")
    deid_manual_edits = models.PositiveIntegerField(default=0, help_text="Number of manual save/redact edits applied on the review page.")
    deid_date_shift_days = EncryptedIntegerField(null=True, blank=True, help_text="Random per-document day offset applied to DATE_TIME entities; subtracted during extraction to restore real dates.")
    deid_client_config = models.ForeignKey(
        'ClientConfiguration', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='deid_runs',
        help_text="ClientConfiguration whose local LLM performed NER for this "
                  "version (LLM engine only).")
    deid_pipeline = models.ForeignKey(
        'TextDeidentificationPipelineConfig', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='deid_runs',
        help_text="The pipeline that produced this deidentified version.")
    deid_reviewed = models.BooleanField(default=False, help_text="User has reviewed the deidentified text; required before extraction when EXTRACTOR_DEID_REQUIRE_REVIEW.")
    deid_review_required = models.BooleanField(default=False, help_text="Per-document review gate: when True, extraction is blocked until deid_reviewed. Defaults to False for CSV row documents (review is optional) and to EXTRACTOR_DEID_REQUIRE_REVIEW for whole-file documents.")
    deid_reviewed_by = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='deid_reviews')
    deid_reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def resolve_path(self):
        '''
        Resolve processed_file_path against MEDIA_ROOT, rejecting absolute
        paths and traversal outside the media directory.
        '''
        if not self.processed_file_path:
            return None
        media_root = Path(settings.MEDIA_ROOT).resolve()
        candidate = (media_root / self.processed_file_path).resolve()
        if media_root != candidate and media_root not in candidate.parents:
            raise ValidationError(f"Processed file path escapes MEDIA_ROOT: {self.processed_file_path}")
        return candidate

    @property
    def effective_patient(self):
        """The patient this document's data belongs to: the per-row patient
        when set (CSV row documents, exact-matched at expansion), otherwise
        the upload's patient (whole-file documents such as PDFs).
        """
        if self.patient_id_id is not None:
            return self.patient_id
        fu = self.file_upload
        return fu.patient_id if fu is not None else None

    @property
    def effective_patient_pk(self):
        """PK of :attr:`effective_patient` (or None). Patient's PK is its
        patient_id, so this is the value FK assignments expect."""
        ep = self.effective_patient
        return ep.patient_id if ep is not None else None

    @property
    def deid_review_pending(self):
        """Whether this deidentified document still needs manual deid review.

        Whole-file documents follow the global EXTRACTOR_DEID_REQUIRE_REVIEW
        setting; CSV row documents follow their per-row deid_review_required
        flag (review is optional for rows). False when the document is not
        deidentified or when review isn't required.
        """
        if not self.deidentified:
            return False
        from django.conf import settings
        from extractor.services.csv_rows import is_row_document
        if is_row_document(self):
            needs = self.deid_review_required
        else:
            needs = getattr(settings, 'EXTRACTOR_DEID_REQUIRE_REVIEW', True)
        return bool(needs and not self.deid_reviewed)

    def __str__(self):
        if self.file_upload_id and self.file_upload.original_filename:
            return self.file_upload.original_filename
        return f"ProcessedText {self.pk}"

    class Meta:
        ordering = ['-created_at']


def _delete_processed_file(sender, instance, **kwargs):
    '''
    Remove the derived file from disk on every deletion path (model delete,
    queryset delete, cascade). Source aliases are skipped: the file belongs to
    the FileUpload and is removed with it.
    '''
    if instance.is_source_alias:
        return
    try:
        file_path = instance.resolve_path()
        if file_path and file_path.is_file():
            file_path.unlink()
            log.info(f"Deleted processed file for ProcessedText {instance.id}")
    except Exception as e:
        log.error(f"Error deleting processed file for ProcessedText {instance.id}: {e}")


post_delete.connect(_delete_processed_file, sender=ProcessedText)

class EntityTypeChoices(models.TextChoices):
    STRING = 'str', 'string'
    BOOLEAN = 'bool', 'boolean'
    FLOAT = 'float', 'float'
    INTEGER = 'int', 'integer'
    DICTIONARY = 'dict', 'dict'
    TUPLE = 'tuple', 'tuple'
    LIST = 'list', 'list'
    DATE = 'datetime.date', 'date'
    DATETIME = 'datetime.datetime','datetime'
    TIMEDELTA = 'datetime.timedelta','timedelta'
    TIME = 'datetime.time','time'


class DatabaseTable(models.Model):
    '''
    A database table refers to the Django model in the Clientapp for which data is to be extracted. Uses ContentType for referential integrity.
    '''
    clientapp_content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, limit_choices_to={'app_label': 'client_app'}, help_text="The client_app model to which this table refers")
    clientapp_table_pk_field_name = models.CharField(max_length=512, help_text="This is the name of field which has the primary key for the table.")
    clientapp_table_fk_fields = models.JSONField(help_text="This a JSON representation of the FK field relationships for the table. It stores the FK relationship between the table and the patient table. Note that the FK relationship can traverse multiple intermediate tables. However the Patient table is the primary table.",null=True,blank=True)
    date_validation_pairs = models.JSONField(null=True, blank=True, help_text="Pairs of (start_date_field, end_date_field) captured from the source model's date_validation_pairs; enforced on extracted records.")
    match_fields = models.JSONField(null=True, blank=True, help_text="Ordered key-sets for duplicate detection before write-back, e.g. [['diagnosis','diagnosis_date']]. Populated from defaults; admin-editable.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.clientapp_content_type.app_label}.{self.clientapp_content_type.model}"

    def clean(self):
        if self.clientapp_content_type:
            try:
                model = self.clientapp_content_type.model_class()
                if model:
                    field_names = [f.name for f in model._meta.get_fields()]
                    
                    if self.clientapp_table_pk_field_name and self.clientapp_table_pk_field_name not in field_names:
                        raise ValidationError({
                            'clientapp_table_pk_field_name': f'PK field "{self.clientapp_table_pk_field_name}" does not exist on {model.__name__}. Available fields: {", ".join(field_names)}'
                        })
            except Exception:
                pass

    class Meta:
        verbose_name = "Entity Table (Database Table)"
        verbose_name_plural = "Entity Tables (Database Tables)"
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['clientapp_content_type'], name='unique_clientapp_content_type')]


class DatabaseField(models.Model):
    '''
    An database field from the client_app application. A collection of fields will be used to make up a response model for Instructor to use. There will also be validation rules which will be extracted from the model definition. Additionally this model will also specify the lookup table, its primary key field name and the value field name if this field is a lookup field.
    '''
    clientapp_database_table = models.ForeignKey(DatabaseTable, on_delete=models.CASCADE)
    clientapp_field_name = models.CharField(max_length=512,help_text="Select the client app Field which is to be extracted")
    field_type = models.CharField(max_length=512, choices=EntityTypeChoices.choices,help_text="Select the type of Field value which is stored in the database")
    field_validation = models.JSONField(help_text="This field will store any additional validation that has been defined for the CHAVI field. This would be converted to pydantic format and used for validating the model output.",null=True,blank=True)
    lookup_field = models.BooleanField(default=False, help_text="The client app database has an extensive number of fields which are linked to lookup tables. These fields need to be extracted with the lookup table data being provided as an enumerated list or a related table in the instructor extraction system.")
    lookup_content_type = models.ForeignKey(ContentType, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'app_label': 'lookup'}, help_text="The lookup table to which this field is linked")
    lookup_table_value_field_name = models.CharField(max_length=512, blank=True, null=True, help_text="The field containing the value which is to be matched / extracted using Instructor")
    lookup_table_pk_field_name = models.CharField(max_length=512, blank=True, null=True, help_text="The field containing the primary key to which the data will be linked")
    lookup_label_fields = models.JSONField(null=True, blank=True, help_text="Ordered list of lookup fields joined into the display label (e.g. ['ctcae_grade','ctcae_description'] -> 'Grade 3 — Severe'). Empty means use lookup_table_value_field_name alone.")
    lookup_config_source = models.CharField(max_length=10, choices=[('auto', 'Auto-discovered'), ('manual', 'Manual')], default='auto', help_text="'auto' = schema discovery may update the lookup field choices; 'manual' = a human set them and discovery must not overwrite.")
    relation_content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True, related_name='extractor_field_relations', help_text="For non-lookup relationship fields: the model this FK points at (e.g. diagnosis for pathology.diagnosis)")
    relation_pk_field = models.CharField(max_length=512, blank=True, null=True, help_text="Primary key field on the related model this FK links to")
    help_text = models.CharField(max_length=512, blank=True, help_text="Help text captured from the source model field; shown to the LLM at extraction time.")
    is_active = models.BooleanField(default=True, help_text="False when the field no longer exists on the source model after re-discovery.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.clientapp_database_table}.{self.clientapp_field_name}"

    def is_extractable(self):
        """
        Whether this field should be sent to the LLM for extraction.

        Excluded:
        - internal relationship fields (non-lookup FKs like pathology.diagnosis)
          — write-back resolves them from parent_record, never from text
        - auto-generated primary keys (uuid default / non-editable, e.g.
          chavi_*_id UUIDs and auto 'id') — generated on save, not document
          content. Natural-key PKs without a default (e.g. study_instance_uid)
          stay extractable.
        """
        if (self.field_validation or {}).get('is_relationship'):
            return False

        table = self.clientapp_database_table
        if table and self.clientapp_field_name == (table.clientapp_table_pk_field_name or ''):
            model_class = table.clientapp_content_type.model_class()
            if model_class:
                try:
                    mf = model_class._meta.get_field(self.clientapp_field_name)
                    if mf.has_default() or not mf.editable:
                        return False
                except Exception:
                    pass
        return True

    def clean(self):
        errors = {}
        
        # Validate that clientapp_field_name exists on the target model
        if self.clientapp_database_table and self.clientapp_field_name:
            try:
                table_model = self.clientapp_database_table.clientapp_content_type.model_class()
                if table_model:
                    field_names = [f.name for f in table_model._meta.get_fields()]
                    if self.clientapp_field_name not in field_names:
                        errors['clientapp_field_name'] = f'Field "{self.clientapp_field_name}" does not exist on {table_model.__name__}. Available fields: {", ".join(field_names)}'
            except Exception:
                pass  # Model may not exist, skip validation
        
        # Validate lookup field requirements
        if self.lookup_field:
            if not self.lookup_content_type:
                errors['lookup_content_type'] = 'Lookup table is required when lookup_field is True.'
            if not self.lookup_table_value_field_name:
                errors['lookup_table_value_field_name'] = 'Lookup table value field name is required when lookup_field is True.'
            if not self.lookup_table_pk_field_name:
                errors['lookup_table_pk_field_name'] = 'Lookup table PK field name is required when lookup_field is True.'
            
            # Validate that specified fields exist on the lookup model
            if self.lookup_content_type:
                try:
                    lookup_model = self.lookup_content_type.model_class()
                    if lookup_model:
                        field_names = [f.name for f in lookup_model._meta.get_fields()]
                        
                        if self.lookup_table_value_field_name and self.lookup_table_value_field_name not in field_names:
                            errors['lookup_table_value_field_name'] = f'Field "{self.lookup_table_value_field_name}" does not exist on {lookup_model.__name__}. Available fields: {", ".join(field_names)}'
                        
                        if self.lookup_table_pk_field_name and self.lookup_table_pk_field_name not in field_names:
                            errors['lookup_table_pk_field_name'] = f'Field "{self.lookup_table_pk_field_name}" does not exist on {lookup_model.__name__}. Available fields: {", ".join(field_names)}'
                except Exception:
                    pass  # Model may not exist, skip field validation
        
        if errors:
            raise ValidationError(errors)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['clientapp_database_table', 'clientapp_field_name'], name='unique_entity_per_table')]
        verbose_name = "Database Table Field"
        verbose_name_plural = "Database Table Fields"
        ordering = ['-created_at']


class ResponseModel(models.Model):
    '''
    A response model is used to define a pydantic model which will be used by instructor to extract the data using LLM. This model will be created from tables and fields in the ResponseModelTable and ResponseModelTableField models.
    '''
    client = models.ForeignKey(ClientConfiguration, on_delete=models.CASCADE,help_text="Client configuration used for data extraction")
    name = models.CharField(max_length=512, help_text="Name of the response model")
    is_complete = models.BooleanField(default=True, help_text="False while the model is mid-wizard (tables/fields not yet chosen); incomplete models are hidden from extraction lists")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"ResponseModel - {self.name} - {self.client.llm_model_name}"

    class Meta:
        ordering = ['-created_at']


class InstructorRole(models.TextChoices):
    '''
    A role is specified for instructor messages for data extraction.
    '''
    SYSTEM = "system", "System"
    USER = "user", "User"


class ResponseModelTable(models.Model):
    '''
    This model is used to define the tables that are selected for extraction in a response model.
    '''
    response_model = models.ForeignKey(ResponseModel, on_delete=models.CASCADE,help_text="Response model for which the fields are defined")
    database_table = models.ForeignKey(DatabaseTable, on_delete=models.CASCADE,help_text="Database table for which the response model is defined")
    auto_added = models.BooleanField(default=False, help_text="True when this table was auto-included as a required ancestor of a selected table")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.response_model} - {self.database_table}"

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['response_model', 'database_table'], name='unique_response_model_database_table')]

class ResponseModelTableField(models.Model):
    '''
    This model is used to define the fields that are selected for extraction in a response model for a specific table.
    '''
    response_model_table = models.ForeignKey(ResponseModelTable, on_delete=models.CASCADE,help_text="Response model table for which the fields are defined")
    field = models.ForeignKey(DatabaseField, on_delete=models.CASCADE,help_text="Database field for which the response model is defined")
    order = models.PositiveIntegerField(default=0, help_text="Order of the field in the response model")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.response_model_table} - {self.field}"

    def clean(self):
        if self.field and self.response_model_table:
            expected_table = self.response_model_table.database_table
            actual_table = self.field.clientapp_database_table
            if expected_table != actual_table:
                raise ValidationError({
                    'field': f'Field "{self.field}" does not belong to table "{expected_table}". It belongs to "{actual_table}".'
                })

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['response_model_table', 'field'], name='unique_response_model_table_field')]


class InstructorMessage(models.Model):
    '''
    This will be storing the prepared prompts which will be passed on to Instructor as a system prompt in a message format such that the data can be extracted.
    '''
    response_model = models.ForeignKey(ResponseModel, on_delete=models.CASCADE,help_text="Response model for which the message is defined")
    role = models.CharField(max_length=10, choices=InstructorRole.choices, help_text="Role of the message sender. The default value is system.", default=InstructorRole.SYSTEM)
    prompt = models.JSONField(help_text="The prompt to be used for data extraction to be passed onto Instructor. Stored as JSON in database.")
    order = models.PositiveIntegerField(default=0, help_text="Explicit ordering of messages; lower numbers are sent first.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.response_model} - {self.role}"

    class Meta:
        ordering = ['order', 'created_at']

class ExtractionStatusChoices(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    AWAITING_MINING = "awaiting_mining", "Awaiting approval: lookup mining"
    AWAITING_EXTRACTION = "awaiting_extraction", "Awaiting approval: extraction"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"
    SKIPPED = "skipped", "Skipped"
    PARTIAL = "partial", "Partial"

class ExtractionJob(models.Model):
    '''
    This will store the data about the extraction job as well as the tokens used for the extraction and the raw response received from the LLM.
    '''
    response_model = models.ForeignKey(ResponseModel, on_delete=models.CASCADE,help_text="Response model for which the extraction is being performed")
    processed_file = models.ForeignKey(ProcessedText, on_delete=models.CASCADE,help_text="The processed text from which the data has been extracted")
    processed_file_chunked = models.BooleanField(default=False, help_text="Whether the processed file has been chunked")
    extraction_start_datetime = models.DateTimeField(null=True, blank=True, help_text="When the extraction started")
    extraction_end_datetime = models.DateTimeField(null=True, blank=True, help_text="When the extraction ended")
    extraction_status = models.CharField(max_length=50, choices=ExtractionStatusChoices.choices, default=ExtractionStatusChoices.PENDING)
    extraction_error = models.TextField(blank=True, null=True, help_text="Error message if extraction failed")
    tokens_used = models.PositiveIntegerField(help_text="Number of tokens used for extraction",null=True,blank=True)
    raw_llm_response = EncryptedTextField(help_text="Raw LLM response as a JSON string, encrypted like extracted_data. For debugging only.",null=True,blank=True)
    input_content_hash = models.CharField(max_length=64, blank=True, help_text="SHA-256 of the processed text this job ran on")
    prompt_snapshot = models.TextField(blank=True, help_text="The exact messages sent to the model (frozen at dispatch)")
    config_snapshot = models.JSONField(null=True, blank=True, help_text="Provider/model/schema version frozen at dispatch")
    retry_count = models.PositiveIntegerField(default=0, help_text="How many instructor retries the provider call used")
    stage_trace = models.JSONField(default=list, blank=True, help_text="Ordered stage artifacts: prompt/result entries shown on the job detail page")
    auto_extract = models.BooleanField(default=False, help_text="When set, the pipeline auto-advances through the mining and extraction stages without manual approval clicks; the extracted-data review remains manual.")
    review_revision = models.PositiveIntegerField(default=0, help_text="Incremented after each approved extraction review")
    extracted_by = models.ForeignKey(User, on_delete=models.CASCADE,help_text="User who performed the extraction")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.response_model} - {self.created_at}"

    class Meta:
        ordering = ['-created_at']


class DataAccuracyChoices(models.TextChoices):
    '''
    This will store the accuracy of the extracted data
    '''
    UNREVIEWED = "unreviewed", "Unreviewed"
    ACCURATE = "accurate", "Accurate"
    PARTIAL = "partial", "Partial"
    INACCURATE = "inaccurate", "Inaccurate"


class ResultStateChoices(models.TextChoices):
    '''
    Whether an extraction result row carries a found value.
    '''
    EXTRACTED = "extracted", "Extracted"
    NOT_FOUND = "not_found", "Not found"
    UNRESOLVED = "unresolved", "Unresolved lookup"


class ReviewChangeChoices(models.TextChoices):
    ACCEPTED = 'accepted', 'Accepted unchanged'
    EDITED = 'edited', 'Edited extracted value'
    FILLED_MISSING = 'filled_missing', 'Filled missing value'
    CLEARED = 'cleared', 'Cleared value'
    OMITTED_UNRESOLVED = 'omitted_unresolved', 'Omitted unresolved value'


class ExtractionBasisChoices(models.TextChoices):
    EXPLICIT = 'explicit', 'Explicitly reported'
    INFERRED = 'inferred', 'Inferred from context'
    CLINICAL_INFERENCE = 'clinical_inference', 'Clinically inferred'
    CALCULATED = 'calculated', 'Calculated from reported values'
    UNKNOWN = 'unknown', 'Unknown'


class ResultSourceChoices(models.TextChoices):
    LLM = 'llm', 'LLM extraction'
    MANUAL_SUPPLEMENT = 'manual_supplement', 'Manual addition'


class ExtractedRecord(models.Model):
    '''
    One extracted record (one row of a clinical table) produced by an extraction
    job. A document may yield several records per table — e.g. two diagnoses.
    '''
    extraction_job = models.ForeignKey(ExtractionJob, on_delete=models.CASCADE, related_name='extracted_records', help_text="Extraction job that produced this record")
    database_table = models.ForeignKey(DatabaseTable, on_delete=models.CASCADE, help_text="The table this record belongs to")
    parent_record = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='child_records', help_text="The extracted parent record this record belongs to (nested extraction)")
    record_index = models.PositiveIntegerField(default=0, help_text="Position of this record within the table's extracted list")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.database_table} record {self.record_index} (job {self.extraction_job_id})"

    class Meta:
        ordering = ['database_table', 'record_index']


class ExtractionResult(models.Model):
    '''
    This will store the extracted data for a specific field. We will also store the details of who verified the data and if the extracted data was correct or not. If the extracted data was edited then it will also be corrected.
    '''
    extraction_job = models.ForeignKey(ExtractionJob, on_delete=models.CASCADE,help_text="Extraction job for which the data has been extracted")
    database_field = models.ForeignKey(DatabaseField, on_delete=models.CASCADE,help_text="Database table field for which the data has been extracted")
    record = models.ForeignKey(ExtractedRecord, on_delete=models.CASCADE, null=True, blank=True, related_name='results', help_text="The extracted record this value belongs to")
    extracted_data = EncryptedTextField(help_text="Extracted data after Instructor parses the text. This will be stored as an encrypted text.")
    result_state = models.CharField(max_length=20, choices=ResultStateChoices.choices, default=ResultStateChoices.EXTRACTED, help_text="extracted / not_found / unresolved-lookup")
    data_accuracy = models.CharField(max_length=50, choices=DataAccuracyChoices.choices, default=DataAccuracyChoices.UNREVIEWED)
    data_edited = models.BooleanField(default=False, help_text="Whether the data was edited by the user")
    edited_data = EncryptedTextField(help_text="Edited data after user edits the extracted data. This will be stored as an encrypted text.",null=True,blank=True)
    review_change = models.CharField(max_length=30, choices=ReviewChangeChoices.choices, blank=True, default='', help_text="Type of change made by the latest approved review")
    source_kind = models.CharField(max_length=20, choices=ResultSourceChoices.choices, default=ResultSourceChoices.LLM, help_text="Whether this value came from the LLM or was manually supplied")
    revision_history = models.JSONField(default=list, blank=True, help_text="Audit trail of review actions: [{action, old, new, user, at}]")
    evidence = EncryptedTextField(null=True, blank=True, help_text="Source-text snippet where this value was found in the processed document; encrypted like extracted_data. Empty when the value couldn't be located verbatim.")
    extraction_basis = models.CharField(max_length=24, choices=ExtractionBasisChoices.choices, blank=True, default='')
    inference_note = EncryptedTextField(null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, help_text="User who verified the data")
    verification_date_time = models.DateTimeField(help_text="Date and time when the data was verified",null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.database_field} - {self.created_at}"

    class Meta:
        ordering = ['-created_at']

class ReviewStatusChoices(models.TextChoices):
    PENDING = 'pending', 'Pending'
    SUPERSEDED = 'superseded', 'Superseded'
    APPROVED = 'approved', 'Approved'


class ExtractionReviewBatch(models.Model):
    '''
    A checked review submission. Pending rows contain only a preview;
    approval records the actual save and the values that were approved.
    '''
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    extraction_job = models.ForeignKey(ExtractionJob, on_delete=models.SET_NULL, null=True, blank=True, related_name='review_batches')
    prepared_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='prepared_extraction_reviews')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_extraction_reviews')
    status = models.CharField(max_length=20, choices=ReviewStatusChoices.choices, default=ReviewStatusChoices.PENDING)
    approved_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    request_key = models.UUIDField()
    source_revision = models.PositiveIntegerField(default=0)
    payload_digest = models.CharField(max_length=64)
    snapshot = EncryptedTextField()
    receipt = EncryptedTextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        job = self.extraction_job_id or 'deleted job'
        return f"Review {self.id} for job {job} - {self.status}"

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['extraction_job', 'prepared_by', 'request_key'], name='unique_review_request'),
            models.CheckConstraint(condition=models.Q(status='approved', approved_at__isnull=False) | ~models.Q(status='approved') & models.Q(approved_at__isnull=True), name='review_approval_time_consistent'),
            models.CheckConstraint(condition=models.Q(status='approved', receipt__isnull=False) | ~models.Q(status='approved'), name='approved_review_has_receipt'),
        ]


class RecordOperationChoices(models.TextChoices):
    CREATE = "create", "Create"
    UPDATE = "update", "Update"
    LINK = "link", "Link"

class RecordCreation(models.Model):
    '''
    This will store the record creation or update from a specific extraction job for a specific table.
    One RecordCreation entry represents one actual record created or updated in client_app (e.g., one Diagnosis).
    '''
    extraction_job = models.ForeignKey(ExtractionJob, on_delete=models.CASCADE,help_text="Extraction job that produced this record")
    database_table = models.ForeignKey(DatabaseTable, on_delete=models.CASCADE,help_text="The table for which the record was created")
    extracted_record = models.ForeignKey(ExtractedRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name='record_creations', help_text="The extracted record that was written back")
    review_batch = models.ForeignKey(ExtractionReviewBatch, on_delete=models.PROTECT, null=True, blank=True, related_name='record_operations', help_text="Approved review that performed this operation")
    created_record_pk = models.CharField(max_length=255, help_text="The actual primary key of the created/updated record in client_app")
    operation = models.CharField(max_length=20, choices=RecordOperationChoices.choices, default=RecordOperationChoices.CREATE, help_text="Whether this was a create or update operation")
    record_created = models.BooleanField(default=False, help_text="Whether the record operation was successful")
    record_created_by = models.ForeignKey(User, on_delete=models.CASCADE,help_text="User who performed the record operation")
    record_created_at = models.DateTimeField(auto_now_add=True, help_text="When the record operation was performed")
    record_created_error = models.TextField(blank=True, null=True, help_text="Error message if record operation failed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.database_table} - {self.created_record_pk} - {self.operation} - {self.record_created_at}"

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['extraction_job', 'database_table', 'created_record_pk', 'operation'], condition=models.Q(review_batch__isnull=True), name='unique_record_operation_per_extraction'),
            models.UniqueConstraint(fields=['review_batch', 'extracted_record'], condition=models.Q(review_batch__isnull=False), name='unique_record_operation_per_review'),
        ]


class RecordCreationField(models.Model):
    '''
    Links specific extracted fields to the record they were used to create/update.
    This allows tracking which ExtractionResult values were applied to which RecordCreation.
    '''
    record_creation = models.ForeignKey(RecordCreation, on_delete=models.CASCADE,help_text="The record creation this field belongs to")
    extraction_result = models.ForeignKey(ExtractionResult, on_delete=models.CASCADE,help_text="The extracted field value")
    previous_value = models.TextField(blank=True, null=True, help_text="Previous value before update (for update operations)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.record_creation} - {self.extraction_result.database_field}"

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['record_creation', 'extraction_result'], name='unique_field_per_record_creation')]


class EmbeddingConfiguration(models.Model):
    '''
    Configuration for the embedding model used for semantic search in lookup matching.
    '''
    model_name = models.CharField(
        max_length=255,
        help_text="Name of the embedding model (e.g., 'all-MiniLM-L6-v2', 'BioBERT')"
    )
    model_provider = models.CharField(
        max_length=100,
        default='sentence-transformers',
        help_text="Provider: 'sentence-transformers', 'openai', 'huggingface'"
    )
    embedding_dimension = models.IntegerField(
        help_text="Dimension of the embedding vectors (e.g., 384, 768, 1536)"
    )
    api_key = EncryptedCharField(
        max_length=512,
        blank=True,
        null=True,
        help_text="Provider credential: API key for OpenAI endpoints, or a Hugging Face access token (hf_..., created at hf.co/settings/tokens) for local sentence-transformers models. "
                  "Recommended for HF: leave blank and set HF_TOKEN once in the environment file (.env) — it is used by every model download in the app. "
                  "A value here takes precedence for this configuration."
    )
    base_url = models.CharField(
        max_length=512,
        blank=True,
        null=True,
        help_text="Base URL for OpenAI-compatible embedding endpoints (leave blank for api.openai.com)"
    )
    version = models.PositiveIntegerField(
        default=1,
        help_text="Index generation. New builds write under version+1 and only become live when the build succeeds."
    )
    candidate_threshold = models.FloatField(
        default=0.5,
        help_text="Minimum similarity (0-1) when picking candidate options to show the LLM — looser than match threshold"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this configuration is currently active"
    )
    similarity_threshold = models.FloatField(
        default=0.7,
        help_text="Minimum similarity score (0-1) for considering a match valid"
    )
    top_k_results = models.IntegerField(
        default=5,
        help_text="Number of top similar results to show to LLM"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        # Optional endpoint for OpenAI-compatible providers; blank means api.openai.com
        if self.base_url:
            self.base_url = validate_base_url(self.base_url, 'embedding base URL')
        # The vector column is dimensionless — each config declares its own
        # dimension and providers verify the model's real output against it.
        if self.embedding_dimension is not None and self.embedding_dimension <= 0:
            raise ValidationError(
                {'embedding_dimension': 'Embedding dimension must be a positive integer.'}
            )

    def __str__(self):
        return f"{self.model_name} ({'Active' if self.is_active else 'Inactive'})"
    
    class Meta:
        ordering = ['-is_active', '-created_at']
        verbose_name = "Embedding Configuration"
        verbose_name_plural = "Embedding Configurations"


class LookupEmbedding(models.Model):
    '''
    Pre-computed embeddings for lookup table entries to enable fast semantic search.
    Uses pgvector for efficient similarity search.
    '''
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        limit_choices_to={'app_label': 'lookup'},
        help_text="The lookup table this embedding belongs to"
    )
    object_id = models.CharField(
        max_length=255,
        help_text="Primary key of the lookup record"
    )
    field_name = models.CharField(
        max_length=255,
        help_text="Field name that was embedded (e.g., 'icd_description')"
    )
    text_value = models.TextField(
        help_text="The original text that was embedded"
    )
    embedding = VectorField(
        # Dimensionless column: rows for different configs may use different
        # dimensions; queries filter by config + index_version before distance.
        help_text="Vector embedding of the text"
    )
    embedding_config = models.ForeignKey(
        EmbeddingConfiguration,
        on_delete=models.CASCADE,
        help_text="Configuration used to generate this embedding"
    )
    index_version = models.PositiveIntegerField(
        default=1,
        help_text="Index generation this embedding belongs to; queries only use rows matching the config's live version"
    )
    is_current = models.BooleanField(
        default=True,
        help_text="False when the lookup record was deleted or its text changed since the embedding was computed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.content_type.model}.{self.object_id} - {self.field_name}"
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['content_type', 'field_name']),
            models.Index(fields=['object_id']),
        ]
        constraints = [
            models.UniqueConstraint(
                # index_version is part of the key so a refresh build writes a
                # new generation alongside the live one (build-then-swap);
                # without it every refresh insert collides with the live row.
                fields=['content_type', 'object_id', 'field_name', 'embedding_config', 'index_version'],
                name='unique_lookup_embedding'
            )
        ]
        verbose_name = "Lookup Embedding"
        verbose_name_plural = "Lookup Embeddings"


class BackgroundTask(models.Model):
    """
    Track background task progress without external dependencies.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('complete', 'Complete'),
        ('failed', 'Failed'),
    ]
    
    task_id = models.CharField(max_length=100, unique=True, db_index=True)
    task_name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Progress tracking
    current_step = models.CharField(max_length=255, blank=True)
    progress_percent = models.IntegerField(default=0)
    total_items = models.IntegerField(default=0)
    processed_items = models.IntegerField(default=0)
    
    # Results
    result_data = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.task_name} ({self.status})"
    
    def mark_running(self):
        self.status = 'running'
        self.started_at = timezone.now()
        self.save(update_fields=['status', 'started_at'])
    
    def mark_complete(self, result_data=None):
        self.status = 'complete'
        self.progress_percent = 100
        self.completed_at = timezone.now()
        if result_data:
            self.result_data = result_data
        self.save(update_fields=['status', 'progress_percent', 'completed_at', 'result_data'])
    
    def mark_failed(self, error_message):
        self.status = 'failed'
        self.error_message = error_message
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'error_message', 'completed_at'])
    
    def update_progress(self, current_step, processed_items=None, total_items=None):
        self.current_step = current_step
        if processed_items is not None:
            self.processed_items = processed_items
        if total_items is not None:
            self.total_items = total_items
        
        # Calculate percentage
        if self.total_items > 0:
            self.progress_percent = int((self.processed_items / self.total_items) * 100)
        
        self.save(update_fields=['current_step', 'processed_items', 'total_items', 'progress_percent'])

