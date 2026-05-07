from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models
from django.urls import reverse
from PIL import Image, ImageDraw, ImageFont
import random
import os
from django.conf import settings


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, phone, password=None):
        if not email:
            raise ValueError('Users must have an email address')
        user = self.model(
            email=self.normalize_email(email),
            name=name,
            surname=surname,
            phone=phone,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, phone, password=None):
        user = self.create_user(
            email=email,
            name=name,
            surname=surname,
            phone=phone,
            password=password,
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    email = models.EmailField(unique=True, max_length=254)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=12, unique=True)
    github_url = models.URLField(blank=True)
    about = models.TextField(max_length=256, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # For variant 1: favorites
    favorites = models.ManyToManyField('projects.Project', blank=True, related_name='interested_users')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname', 'phone']

    def __str__(self):
        return f"{self.name} {self.surname}"

    def get_full_name(self):
        return f"{self.name} {self.surname}"

    def get_short_name(self):
        return self.name

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.avatar:
            self.generate_avatar()
            super().save(update_fields=['avatar'])

    def generate_avatar(self):
        # Generate avatar with first letter of name
        size = (100, 100)
        img = Image.new('RGB', size, color=self.get_random_color())
        draw = ImageDraw.Draw(img)
        font_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'arial.ttf')  # Assuming font exists
        try:
            font = ImageFont.truetype(font_path, 50)
        except:
            font = ImageFont.load_default()
        text = self.name[0].upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size[0] - text_width) / 2
        y = (size[1] - text_height) / 2
        draw.text((x, y), text, fill='white', font=font)
        avatar_path = f'avatars/{self.id}_avatar.png'
        full_path = os.path.join(settings.MEDIA_ROOT, avatar_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        img.save(full_path)
        self.avatar = avatar_path

    def get_random_color(self):
        colors = [
            '#FF5733', '#33FF57', '#3357FF', '#F033FF', '#FF33A1',
            '#33FFF5', '#F5FF33', '#FF8C33', '#8CFF33', '#338CFF'
        ]
        return random.choice(colors)

    @property
    def owned_projects(self):
        return self.project_set.all()

    @property
    def participated_projects(self):
        return self.participated_projects.all()

    def get_absolute_url(self):
        return reverse('user_detail', kwargs={'pk': self.pk})
