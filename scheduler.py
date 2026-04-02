import logging
import uuid
import asyncio
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from uploader import upload_to_youtube
from database import Database

logger = logging.getLogger(__name__)
db = Database()


class VideoScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        self.application = None
        logger.info("Scheduler started.")

    def set_application(self, app):
        """Inject Telegram app for sending messages."""
        self.application = app

    def schedule_upload(
        self,
        filepath: str,
        title: str,
        description: str,
        tags: list,
        schedule_time: datetime,
    ) -> str:
        """Schedule a video upload. Returns job_id."""
        job_id = str(uuid.uuid4())[:8]

        self.scheduler.add_job(
            func=self._run_upload,
            trigger=DateTrigger(run_date=schedule_time),
            args=[job_id, filepath, title, description, tags],
            id=job_id,
            replace_existing=True,
        )

        logger.info(f"Scheduled job {job_id}: '{title}' at {schedule_time}")
        return job_id

    def _run_upload(self, job_id, filepath, title, description, tags):
        """Runs at scheduled time (SYNC function now)."""
        logger.info(f"Running scheduled upload: {job_id} - {title}")
        db.update_status(job_id, "uploading")

        try:
            result = upload_to_youtube(filepath, title, description, tags)
            db.update_status(job_id, "done", result.get("url"))

            logger.info(f"Job {job_id} done: {result.get('url')}")

            # Send Telegram notification safely
            if self.application:
                chat_id = self._get_owner_chat_id()
                if chat_id:
                    asyncio.run(
                        self.application.bot.send_message(
                            chat_id=chat_id,
                            text=(
                                f"🎉 Upload Complete!\n\n"
                                f"📹 {title}\n"
                                f"🔗 {result.get('url')}\n"
                                f"🆔 Job: {job_id}"
                            ),
                        )
                    )

        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            db.update_status(job_id, "failed")

            if self.application:
                chat_id = self._get_owner_chat_id()
                if chat_id:
                    asyncio.run(
                        self.application.bot.send_message(
                            chat_id=chat_id,
                            text=f"❌ Upload failed for job {job_id}\n\n{str(e)}",
                        )
                    )

    def cancel_job(self, job_id: str) -> bool:
        try:
            self.scheduler.remove_job(job_id)
            return True
        except Exception:
            return False

    def _get_owner_chat_id(self):
        from config import AUTHORIZED_USER_ID
        return AUTHORIZED_USER_ID or None

    def get_pending_jobs(self):
        return [
            {
                "id": job.id,
                "next_run": job.next_run_time,
            }
            for job in self.scheduler.get_jobs()
        ]