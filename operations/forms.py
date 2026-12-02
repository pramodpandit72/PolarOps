from datetime import timedelta
import uuid

from django import forms
from django.utils import timezone

from .models import (
    Location, Expedition, Personnel, Asset, Supply, Logistics, Maintenance, Task
)

TAILWIND_INPUT = (
    "w-full h-10 px-3.5 py-2 rounded-md border border-[#CBD5E1] dark:border-[#334155] "
    "bg-white dark:bg-[#0B1220] text-[#0F172A] dark:text-[#F8FAFC] placeholder:text-slate-400 dark:placeholder:text-slate-500 "
    "focus:outline-none focus:border-[#15803D] dark:focus:border-[#22C55E] focus:ring-2 focus:ring-[#15803D]/20 text-sm transition-colors"
)

TAILWIND_SELECT = (
    "w-full h-10 px-3.5 py-2 rounded-md border border-[#CBD5E1] dark:border-[#334155] "
    "bg-white dark:bg-[#0B1220] text-[#0F172A] dark:text-[#F8FAFC] "
    "focus:outline-none focus:border-[#15803D] dark:focus:border-[#22C55E] focus:ring-2 focus:ring-[#15803D]/20 text-sm transition-colors"
)

TAILWIND_TEXTAREA = (
    "w-full px-3.5 py-2.5 rounded-md border border-[#CBD5E1] dark:border-[#334155] "
    "bg-white dark:bg-[#0B1220] text-[#0F172A] dark:text-[#F8FAFC] placeholder:text-slate-400 dark:placeholder:text-slate-500 "
    "focus:outline-none focus:border-[#15803D] dark:focus:border-[#22C55E] focus:ring-2 focus:ring-[#15803D]/20 text-sm transition-colors"
)


def _generate_unique_code(model_cls, field_name, prefix):
    """Generate a unique uppercase identifier for auto-created Location/Expedition records."""
    while True:
        candidate = f"{prefix}-{uuid.uuid4().hex[:6].upper()}"
        if not model_cls.objects.filter(**{field_name: candidate}).exists():
            return candidate


def _resolve_custom_location(name, region='', latitude='', longitude=''):
    """Return an existing Location matching name (case-insensitive) or create a new one."""
    clean_name = name.strip()
    existing = Location.objects.filter(name__iexact=clean_name).first()
    if existing:
        return existing
    clean_region = (region or '').strip() or 'Polar Field Region'
    return Location.objects.create(
        location_id=_generate_unique_code(Location, 'location_id', 'LOC'),
        name=clean_name,
        region=clean_region,
        latitude=(latitude or '').strip(),
        longitude=(longitude or '').strip(),
        location_type='Field Location',
    )


def _resolve_custom_expedition(name, location=None):
    """Return an existing Expedition matching name (case-insensitive) or create a new one."""
    clean_name = name.strip()
    existing = Expedition.objects.filter(name__iexact=clean_name).first()
    if existing:
        return existing
    today = timezone.now().date()
    return Expedition.objects.create(
        expedition_id=_generate_unique_code(Expedition, 'expedition_id', 'EXP'),
        name=clean_name,
        location=location,
        start_date=today,
        end_date=today + timedelta(days=30),
        status='Planned',
    )


def _generate_unique_personnel_email():
    """Generate a unique placeholder email for auto-created Personnel entries."""
    while True:
        candidate = f"field-{uuid.uuid4().hex[:8]}@polarops.local"
        if not Personnel.objects.filter(email=candidate).exists():
            return candidate


def _resolve_custom_personnel(name, role='', expedition=None):
    """Return an existing Personnel matching name (case-insensitive) or create a new one."""
    clean_name = name.strip()
    existing = Personnel.objects.filter(name__iexact=clean_name).first()
    if existing:
        return existing
    clean_role = (role or '').strip() or 'Researcher'
    return Personnel.objects.create(
        name=clean_name,
        email=_generate_unique_personnel_email(),
        role=clean_role,
        expedition=expedition,
        status='Active',
    )


def _resolve_custom_asset(name, serial_number=''):
    """Return an existing Asset matching name (case-insensitive) or create a new one."""
    clean_name = name.strip()
    existing = Asset.objects.filter(name__iexact=clean_name).first()
    if existing:
        return existing
    return Asset.objects.create(
        asset_id=_generate_unique_code(Asset, 'asset_id', 'AST'),
        name=clean_name,
        serial_number=(serial_number or '').strip(),
        category='Other',
        status='Available',
    )


class CustomRelationMixin:
    """Allow ModelForms to accept either predefined/FK selections or custom-entered values."""

    enable_custom_location = False
    enable_custom_expedition = False
    enable_custom_assigned_personnel = False
    enable_custom_asset = False
    enable_custom_role = False
    enable_custom_transport_method = False
    enable_custom_maintenance_type = False

    _CUSTOM_CHOICE_SPECS = (
        (
            'enable_custom_role',
            'role',
            'custom_role',
            Personnel.ROLE_CHOICES,
            '— Select a Role —',
            'Enter your custom Role (e.g. Ice Core Specialist)',
            'Please select a role or enter a custom role.',
        ),
        (
            'enable_custom_transport_method',
            'transport_method',
            'custom_transport_method',
            Logistics.TRANSPORT_CHOICES,
            '— Select Transport Method —',
            'Enter custom Transport Method (e.g. Polar Drone Airlift)',
            'Please select a transport method or enter a custom one.',
        ),
        (
            'enable_custom_maintenance_type',
            'maintenance_type',
            'custom_maintenance_type',
            Maintenance.TYPE_CHOICES,
            '— Select Service Type —',
            'Enter custom Service Type (e.g. Thermal Hull Inspection)',
            'Please select a service type or enter a custom one.',
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.enable_custom_location and 'location' in self.fields:
            self.fields['location'].empty_label = '— Select existing Base / Location —'
            self.fields['custom_location'] = forms.CharField(
                required=False,
                max_length=150,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Enter your Base / Location name (e.g. Bharati Research Station)',
                }),
            )
            self.fields['custom_location_region'] = forms.CharField(
                required=False,
                max_length=150,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Region / Coordinates (optional, e.g. East Antarctica)',
                }),
            )
            self.fields['custom_location_latitude'] = forms.CharField(
                required=False,
                max_length=50,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Latitude (optional, e.g. 78.9235)',
                }),
            )
            self.fields['custom_location_longitude'] = forms.CharField(
                required=False,
                max_length=50,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Longitude (optional, e.g. 11.9099)',
                }),
            )

        if self.enable_custom_expedition and 'expedition' in self.fields:
            self.fields['expedition'].empty_label = '— Select existing Expedition —'
            self.fields['custom_expedition'] = forms.CharField(
                required=False,
                max_length=180,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Enter your Expedition name (e.g. Antarctic Ice Traverse 2026)',
                }),
            )

        if self.enable_custom_assigned_personnel and 'assigned_personnel' in self.fields:
            self.fields['assigned_personnel'].empty_label = '— Select existing Personnel —'
            self.fields['custom_assigned_personnel'] = forms.CharField(
                required=False,
                max_length=150,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Enter personnel full name (e.g. Dr. Elena Vance)',
                }),
            )
            self.fields['custom_assigned_personnel_role'] = forms.CharField(
                required=False,
                max_length=50,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Role (optional, e.g. Field Glaciologist)',
                }),
            )

        if self.enable_custom_asset and 'asset' in self.fields:
            self.fields['asset'].required = False
            self.fields['asset'].empty_label = '— Select existing Asset / Equipment —'
            self.fields['custom_asset'] = forms.CharField(
                required=False,
                max_length=150,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Enter Asset / Equipment name (e.g. Portable Ice Radar Unit)',
                }),
            )
            self.fields['custom_asset_serial'] = forms.CharField(
                required=False,
                max_length=100,
                widget=forms.TextInput(attrs={
                    'class': TAILWIND_INPUT,
                    'placeholder': 'Serial Number (optional, e.g. SN-402)',
                }),
            )

        for flag, field_name, custom_name, choices, empty_opt, placeholder, _ in self._CUSTOM_CHOICE_SPECS:
            if getattr(self, flag) and field_name in self.fields:
                self.fields[field_name] = forms.ChoiceField(
                    required=False,
                    choices=[('', empty_opt)] + list(choices),
                    widget=forms.Select(attrs={'class': TAILWIND_SELECT}),
                )
                self.fields[custom_name] = forms.CharField(
                    required=False,
                    max_length=50,
                    widget=forms.TextInput(attrs={
                        'class': TAILWIND_INPUT,
                        'placeholder': placeholder,
                    }),
                )
                if self.instance and self.instance.pk:
                    current_val = getattr(self.instance, field_name, '')
                    predefined = {val for val, _ in choices}
                    if current_val and current_val not in predefined:
                        self.fields[custom_name].initial = current_val
                        self.initial[field_name] = ''

    def clean(self):
        cleaned_data = super().clean()
        for flag, field_name, custom_name, _, _, _, error_msg in self._CUSTOM_CHOICE_SPECS:
            if getattr(self, flag) and field_name in self.fields:
                custom_val = (cleaned_data.get(custom_name) or '').strip()
                selected_val = (cleaned_data.get(field_name) or '').strip()
                if custom_val:
                    cleaned_data[field_name] = custom_val
                elif not selected_val:
                    self.add_error(field_name, error_msg)

        if self.enable_custom_asset and 'asset' in self.fields:
            custom_asset_name = (cleaned_data.get('custom_asset') or '').strip()
            selected_asset = cleaned_data.get('asset')
            if not selected_asset and not custom_asset_name:
                self.add_error('asset', 'Please select an Asset / Equipment or enter a custom one.')

        return cleaned_data

    def _get_validation_exclusions(self):
        exclude = super()._get_validation_exclusions()
        if self.enable_custom_asset and (self.cleaned_data.get('custom_asset') or '').strip():
            if 'asset' not in exclude:
                exclude.append('asset')
        return exclude

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.enable_custom_location:
            custom_loc = (self.cleaned_data.get('custom_location') or '').strip()
            if custom_loc:
                custom_region = (self.cleaned_data.get('custom_location_region') or '').strip()
                custom_lat = (self.cleaned_data.get('custom_location_latitude') or '').strip()
                custom_lng = (self.cleaned_data.get('custom_location_longitude') or '').strip()
                instance.location = _resolve_custom_location(
                    custom_loc,
                    custom_region,
                    latitude=custom_lat,
                    longitude=custom_lng,
                )

        if self.enable_custom_expedition:
            custom_exp = (self.cleaned_data.get('custom_expedition') or '').strip()
            if custom_exp:
                instance.expedition = _resolve_custom_expedition(
                    custom_exp,
                    location=getattr(instance, 'location', None),
                )

        if self.enable_custom_assigned_personnel:
            custom_person = (self.cleaned_data.get('custom_assigned_personnel') or '').strip()
            if custom_person:
                custom_person_role = (self.cleaned_data.get('custom_assigned_personnel_role') or '').strip()
                instance.assigned_personnel = _resolve_custom_personnel(
                    custom_person,
                    role=custom_person_role,
                    expedition=getattr(instance, 'expedition', None),
                )

        if self.enable_custom_asset:
            custom_asset_name = (self.cleaned_data.get('custom_asset') or '').strip()
            if custom_asset_name:
                custom_serial = (self.cleaned_data.get('custom_asset_serial') or '').strip()
                instance.asset = _resolve_custom_asset(custom_asset_name, serial_number=custom_serial)

        if commit:
            instance.save()
            self.save_m2m()
        return instance


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['location_id', 'name', 'region', 'location_type', 'latitude', 'longitude', 'description']
        widgets = {
            'location_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. LOC-SVAL-01'}),
            'name': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Ny-Ålesund Research Station'}),
            'region': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Svalbard Archipelago (78°55′N)'}),
            'location_type': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'latitude': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. 78.9235 N'}),
            'longitude': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. 11.9099 E'}),
            'description': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 3, 'placeholder': 'Operational facility notes and coordinates...'}),
        }


class ExpeditionForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_location = True

    class Meta:
        model = Expedition
        fields = ['expedition_id', 'name', 'location', 'start_date', 'end_date', 'status', 'objective', 'description']
        widgets = {
            'expedition_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. EXP-2026-05'}),
            'name': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Polar Ice Core Analysis Traverse'}),
            'location': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'start_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'objective': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 2, 'placeholder': 'Primary scientific or logistical objective...'}),
            'description': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 3, 'placeholder': 'Detailed operational brief...'}),
        }


class PersonnelForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_expedition = True
    enable_custom_role = True

    class Meta:
        model = Personnel
        fields = ['name', 'email', 'role', 'contact', 'expedition', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Dr. Astrid Lindqvist'}),
            'email': forms.EmailInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'name@polarops.local'}),
            'role': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'contact': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. +47 79 02 33 01 / Sat-Phone #04'}),
            'expedition': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
        }


class AssetForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_location = True
    enable_custom_expedition = True

    class Meta:
        model = Asset
        fields = [
            'asset_id', 'name', 'category', 'serial_number', 'location', 
            'expedition', 'status', 'acquisition_date', 'last_maintenance_date', 'next_maintenance_date'
        ]
        widgets = {
            'asset_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. AST-SNOW-05'}),
            'name': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Yamaha VK540 Snowmobile Unit C'}),
            'category': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'serial_number': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. SN-8849-AK'}),
            'location': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'expedition': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'acquisition_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'last_maintenance_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
        }


class SupplyForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_location = True

    class Meta:
        model = Supply
        fields = ['supply_id', 'name', 'category', 'quantity', 'unit', 'minimum_required_quantity', 'location', 'storage_location', 'expiry_date']
        widgets = {
            'supply_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. SUP-FUEL-09'}),
            'name': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. High-Calorie Polar Ration Packs'}),
            'category': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'quantity': forms.NumberInput(attrs={'class': TAILWIND_INPUT}),
            'unit': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Liters, Packs, Kits, Units'}),
            'minimum_required_quantity': forms.NumberInput(attrs={'class': TAILWIND_INPUT}),
            'location': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'storage_location': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Hangar 2, Shelf B-4'}),
            'expiry_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
        }


class LogisticsForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_expedition = True
    enable_custom_transport_method = True

    class Meta:
        model = Logistics
        fields = ['shipment_id', 'expedition', 'item_description', 'origin', 'destination', 'transport_method', 'dispatch_date', 'expected_arrival', 'status']
        widgets = {
            'shipment_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. LOG-AIR-2605'}),
            'expedition': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'item_description': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Replacement Generator Fuel Injectors'}),
            'origin': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Tromsø Logistics Depot'}),
            'destination': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Summit Station Greenland'}),
            'transport_method': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'dispatch_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'expected_arrival': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
        }


class MaintenanceForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_asset = True
    enable_custom_maintenance_type = True

    class Meta:
        model = Maintenance
        fields = ['maintenance_id', 'asset', 'maintenance_type', 'maintenance_date', 'next_maintenance_date', 'status', 'description', 'notes']
        widgets = {
            'maintenance_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. MNT-2026-12'}),
            'asset': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'maintenance_type': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'maintenance_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'description': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 2, 'placeholder': 'Work performed or scheduled service tasks...'}),
            'notes': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 2, 'placeholder': 'Observations, technician initials, parts used...'}),
        }


class TaskForm(CustomRelationMixin, forms.ModelForm):
    enable_custom_assigned_personnel = True
    enable_custom_expedition = True

    class Meta:
        model = Task
        fields = ['task_id', 'title', 'assigned_personnel', 'expedition', 'priority', 'due_date', 'status', 'description']
        widgets = {
            'task_id': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. TSK-2610'}),
            'title': forms.TextInput(attrs={'class': TAILWIND_INPUT, 'placeholder': 'e.g. Pre-Departure Weather Station Calibration'}),
            'assigned_personnel': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'expedition': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'priority': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'due_date': forms.DateInput(attrs={'class': TAILWIND_INPUT, 'type': 'date'}),
            'status': forms.Select(attrs={'class': TAILWIND_SELECT}),
            'description': forms.Textarea(attrs={'class': TAILWIND_TEXTAREA, 'rows': 3, 'placeholder': 'Operational task details and instructions...'}),
        }
