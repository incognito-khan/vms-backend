from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, AbstractUser, PermissionsMixin
from django.core.validators import EmailValidator

# -------------------------
# Organization
# -------------------------
class Organization(models.Model):
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # hashes safely
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ORG_ADMIN = "ORG_ADMIN"
    MANAGER = "MANAGER"
    STAFF = "STAFF"
    AUDITOR = "AUDITOR"

    ROLE_CHOICES = [
        (ORG_ADMIN, "ORG_ADMIN"),
        (MANAGER, "MANAGER"),
        (STAFF, "STAFF"),
        (AUDITOR, "AUDITOR"),
    ]

    email = models.EmailField(
        unique=True,
        max_length=254
    )

    full_name = models.CharField(
        max_length=150,
        blank=True
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email


# -------------------------
# Vendor
# -------------------------
class Vendor(models.Model):
    ACTIVE = 'ACTIVE'
    NON_COMPLIANT = 'NON_COMPLIANT'

    STATUS_CHOICES = [
        (ACTIVE, 'ACTIVE'),
        (NON_COMPLIANT, 'NON_COMPLIANT'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -------------------------
# Vendor Documents
# -------------------------
class VendorDocument(models.Model):
    NDA = 'NDA'
    TAX = 'TAX'
    ISO = 'ISO'

    DOC_TYPE_CHOICES = [
        (NDA, 'NDA'),
        (TAX, 'TAX'),
        (ISO, 'ISO'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES)
    file = models.FileField(upload_to='vendor_documents/')
    expiry_date = models.DateField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.vendor.name} - {self.document_type}"


# -------------------------
# Contract
# -------------------------
class Contract(models.Model):
    DRAFT = 'DRAFT'
    PENDING_APPROVAL = 'PENDING_APPROVAL'
    ACTIVE = 'ACTIVE'
    EXPIRED = 'EXPIRED'
    REJECTED = 'REJECTED'

    STATUS_CHOICES = [
        (DRAFT, 'DRAFT'),
        (PENDING_APPROVAL, 'PENDING_APPROVAL'),
        (ACTIVE, 'ACTIVE'),
        (EXPIRED, 'EXPIRED'),
        (REJECTED, 'REJECTED'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    value = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=DRAFT)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.vendor.name} - {self.status}"


# -------------------------
# Approval
# -------------------------
class Approval(models.Model):
    APPROVED = 'APPROVED'
    REJECTED = 'REJECTED'

    STATUS_CHOICES = [
        (APPROVED, 'APPROVED'),
        (REJECTED, 'REJECTED'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='approvals')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    approved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.contract.id} - {self.status}"


# -------------------------
# Audit Log
# -------------------------
class AuditLog(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    actor = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=50)
    entity_type = models.CharField(max_length=50)
    entity_id = models.UUIDField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['organization', 'timestamp']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]

    def __str__(self):
        return f"{self.action} - {self.entity_type}"
