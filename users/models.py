from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('middleman', 'Middleman'),
        ('donor', 'Donor'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='donor')
    is_approved = models.BooleanField(default=True)  # Default True for donors, will be False for new middlemen

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class FoodRequest(models.Model):
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('pending', 'Pending'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
    ]

    DISASTER_CHOICES = [
        ('earthquake', 'Earthquake'),
        ('flood', 'Flood'),
        ('hurricane', 'Hurricane'),
        ('wildfire', 'Wildfire'),
        ('tornado', 'Tornado'),
        ('pandemic', 'Pandemic'),
        ('other', 'Other')
    ]

    middleman = models.ForeignKey(User, on_delete=models.CASCADE, related_name='food_requests')
    donor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='accepted_requests')
    title = models.CharField(max_length=200)
    description = models.TextField()
    type_of_disaster = models.CharField(max_length=20, choices=DISASTER_CHOICES, default='other')
    phone_number = models.CharField(max_length=30, blank=True)
    need_type = models.TextField(default='food', help_text='Select one or more survival needs')
    need_quantity = models.IntegerField(default=1)
    quantity = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def formatted_need_type(self):
        """Return formatted survival needs and quantities for display."""
        if not self.need_type:
            return "No survival needs specified"

        # Expect serialized values like 'water:5|food:10'
        if '|' in self.need_type or ':' in self.need_type:
            parts = []
            for item in self.need_type.split('|'):
                if not item:
                    continue
                if ':' in item:
                    need, qty = item.split(':', 1)
                    parts.append(f"{need.capitalize()} (Qty: {qty})")
                else:
                    parts.append(f"{item.capitalize()} (Qty: {self.need_quantity})")
            return ", ".join(parts)

        return f"{self.need_type.capitalize()} (Qty: {self.need_quantity})"

    def __str__(self):
        return f"{self.title} by {self.middleman.username}"

    class Meta:
        ordering = ['-created_at']


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('request_accepted', 'Request Accepted'),
        ('request_cancelled', 'Request Cancelled'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    food_request = models.ForeignKey(FoodRequest, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    donor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    message = models.CharField(max_length=500)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.recipient.username} - {self.notification_type}"

    class Meta:
        ordering = ['-created_at']
