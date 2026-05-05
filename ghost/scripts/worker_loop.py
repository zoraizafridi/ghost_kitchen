import time
import traceback
from datetime import datetime

import database as db
from config import FEATURE_FLAGS, WORKER
from services.report_service import save_daily_snapshots


def _acquire_lock() -> bool:
    lock_name = WORKER["LOCK_NAME"]
    res = db.scalar("SELECT GET_LOCK(:name, 0)", {"name": lock_name})
    return int(res or 0) == 1


def _release_lock():
    lock_name = WORKER["LOCK_NAME"]
    db.scalar("SELECT RELEASE_LOCK(:name)", {"name": lock_name})


def _daily_snapshot_key() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def main():
    if not FEATURE_FLAGS["ENABLE_WORKER_LOOP"]:
        print("Worker loop disabled. Set ENABLE_WORKER_LOOP=1 to run.")
        return

    if not _acquire_lock():
        print("Another worker instance is already running. Exiting.")
        return

    print("Starting worker loop. Press Ctrl+C to stop.")
    last_snapshot_date = ""
    while True:
        try:
            db.sync_order_automation()

            now = datetime.now()
            if now.hour >= WORKER["SNAPSHOT_HOUR_24"]:
                today = _daily_snapshot_key()
                if today != last_snapshot_date:
                    files = save_daily_snapshots(WORKER["SNAPSHOT_DIR"])
                    db.log_audit_event(
                        actor_user_id=0,
                        event_type="daily_snapshot_saved",
                        entity_type="System",
                        entity_id=0,
                        details_json={"files": files},
                    )
                    last_snapshot_date = today

            time.sleep(WORKER["SLEEP_SECONDS"])
        except KeyboardInterrupt:
            print("Worker stopped by user.")
            _release_lock()
            return
        except Exception as e:
            db.log_system_error(
                source="scripts.worker_loop",
                error_message=str(e),
                context_json={"traceback": traceback.format_exc()},
            )
            time.sleep(WORKER["SLEEP_SECONDS"])


if __name__ == "__main__":
    try:
        main()
    finally:
        _release_lock()
