from django.db import models

class Prompt(models.Model):
    text = models.TextField()
    match_id = models.CharField(max_length=64)
    api_data = models.JSONField(default=dict)
    news_data = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

class Script(models.Model):
    prompt = models.ForeignKey(Prompt, on_delete=models.CASCADE)
    script_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    match = models.CharField(max_length=255)

class GeneratedVideo(models.Model):
    script = models.ForeignKey(Script, on_delete=models.CASCADE)
    video_file = models.FileField(upload_to='videos/')
    created_at = models.DateTimeField(auto_now_add=True)
    tiktok_url = models.URLField(null=True)
    uploaded_at = models.DateTimeField(null=True)
    metadata = models.JSONField(default=dict)
    heatmap_file = models.FileField(upload_to='heatmaps/', null=True)
