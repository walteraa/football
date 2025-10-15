from celery import chain
from videos.tasks import (
    collect_data_and_generate_script_local,
    generate_video_with_overlays,
    upload_to_tiktok,
)

def run_local_llm_pipeline(match_id):
    chain(
        collect_data_and_generate_script_local.s(match_id) |
        generate_video_with_overlays.s() |
        upload_to_tiktok.s()
    )()
