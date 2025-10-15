from celery import shared_task
from .models import Prompt, Script, GeneratedVideo
from .utils import get_match_statistics, get_news_headlines, query_local_llm
from moviepy.editor import ImageClip, AudioFileClip, TextClip, concatenate_videoclips
from gtts import gTTS
from django.utils import timezone

@shared_task
def collect_data_and_generate_script_local(match_id):
    stats, heatmap_path = get_match_statistics(match_id)
    teams = list({stat.get('team', '') for stat in stats if stat.get('team')})[:2]
    headlines = get_news_headlines(f"{teams[0]} {teams[1]}")
    stats_summary = "\n".join([
        f"{stat.get('team', '')}: {stat.get('type', '')} - {stat.get('value', '')}" for stat in stats
    ])
    news_summary = "\n".join(headlines)
    prompt_str = (
        f"Analyze tactically the game between {teams[0]} and {teams[1]} using the following stats:\n{stats_summary}\n"
        f"And recent news headlines:\n{news_summary}\n"
        "Produce a tactical, humorous script in English as Professor Pardal, for up to 5 minutes, focusing on key tactical actions, heatmap trends, and the winning team's approach."
    )
    prompt_obj = Prompt.objects.create(text=prompt_str, match_id=match_id, api_data=stats, news_data=headlines)
    script_text = query_local_llm(prompt_str, model="llama3", max_tokens=800)
    script = Script.objects.create(prompt=prompt_obj, script_text=script_text, match=f"{teams[0]} vs {teams[1]}")
    return {'script_id': script.id, 'heatmap_path': heatmap_path, 'stats': stats}

@shared_task
def generate_video_with_overlays(data):
    script_id = data['script_id']
    heatmap_path = data['heatmap_path']
    stats = data['stats']
    script = Script.objects.get(id=script_id)

    tts = gTTS(text=script.script_text, lang='en', slow=False)
    audio_path = f"/tmp/audio_{script_id}.mp3"
    tts.save(audio_path)

    pardal_img = "static/professor_pardal.png"
    pardal_clip = ImageClip(pardal_img).set_duration(20)
    heatmap_clip = ImageClip(heatmap_path).set_duration(20)
    stats_text = "\n".join([f"{stat.get('team', '')}: {stat.get('type', '')} - {stat.get('value', '')}" for stat in stats])
    stats_clip = TextClip(stats_text, fontsize=24, color='yellow').set_duration(20).set_position(("center", "bottom"))

    audio_clip = AudioFileClip(audio_path)
    video = concatenate_videoclips([pardal_clip, heatmap_clip, stats_clip]).set_audio(audio_clip)
    video_path = f"media/videos/video_{script_id}.mp4"
    video.write_videofile(video_path, fps=24)

    gen_video = GeneratedVideo.objects.create(
        script=script, video_file=video_path, heatmap_file=heatmap_path
    )
    return gen_video.id

@shared_task
def upload_to_tiktok(video_id):
    video = GeneratedVideo.objects.get(id=video_id)
    match = video.script.match
    teams = [team.strip() for team in match.split("vs")]
    hashtags = [f"#{team.replace(' ', '')}" for team in teams]
    round_number = "30"
    hashtags.append(f"#round{round_number}")
    if set(teams) == set(["Palmeiras", "São Paulo"]):
        hashtags.append("#choquerei")
    result = {
        "video_url": "https://tiktok.com/example",
        "status": "success"
    }
    video.tiktok_url = result['video_url']
    video.uploaded_at = timezone.now()
    video.metadata = result
    video.save()
    return result['video_url']
