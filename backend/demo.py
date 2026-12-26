"""Private local testing only. Never connects to configured MySQL or Redis."""
import os, secrets
from pathlib import Path
from datetime import date, time, timedelta
os.chdir(Path(__file__).resolve().parent)
os.environ.update(DATABASE_URL="sqlite:///./practice.db", SECRET_KEY=secrets.token_hex(32))
import fakeredis
from app.services import redis_client
redis_client.redis_client = fakeredis.FakeRedis(decode_responses=True)
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.slot import Slot
from app.models.procurement_center import ProcurementCenter
from seed_centers import seed_centers
import uvicorn

if __name__ == "__main__":
    seed_centers()
    with SessionLocal() as db:
        if not db.query(User).filter_by(phone="+919000000001").first():
            db.add(User(name="Demo officer", phone="+919000000001", role="OFFICER"))
        centers = db.query(ProcurementCenter).all()
        assert centers, "Check the centre workbook"
        tomorrow = date.today()+timedelta(days=1)
        for center in centers:
            if not db.query(Slot).filter_by(center_id=center.id, slot_date=tomorrow).first():
                for hour in (10,14):
                    db.add(Slot(center_id=center.id,slot_date=tomorrow,start_time=time(hour),
                                end_time=time(hour+1),capacity=12))
        db.commit()
    uvicorn.run(app, host=os.getenv("DEMO_HOST","127.0.0.1"), port=int(os.getenv("DEMO_PORT","8000")))
