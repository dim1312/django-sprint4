from django import forms
from django.utils import timezone

from .models import Comment, Post, User

DATETIME_FORMAT = '%Y-%m-%dT%H:%M'


class PostForm(forms.ModelForm):

    class Meta:
        model = Post
        fields = (
            'title', 'text', 'pub_date', 'location', 'category', 'image'
        )
        widgets = {
            'text': forms.Textarea(attrs={'rows': 6}),
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format=DATETIME_FORMAT
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['pub_date'].initial = timezone.localtime


class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ('text', )
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
