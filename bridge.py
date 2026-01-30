import firebase_admin
from firebase_admin import credentials, firestore
import subprocess
import time
import os
import json

# محاولة قراءة مفاتيح فيربيس من متغيرات البيئة أو ملف
if "FIREBASE_CONFIG" in os.environ:
    cred = credentials.Certificate(json.loads(os.environ["FIREBASE_CONFIG"]))
else:
    # إذا لم توجد في البيئة، يبحث عن ملف (للاختبار المحلي)
    cred = credentials.Certificate("serviceAccount.json")

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()
active_bots = {}

print("🚀 Bot Server Started...")

while True:
    try:
        # البحث عن البوتات التي حالتها 'running'
        docs = db.collection_group('bots').where('status', '==', 'running').stream()
        
        current_ids = []
        for doc in docs:
            bot = doc.to_dict()
            bot_id = doc.id
            current_ids.append(bot_id)
            
            if bot_id not in active_bots:
                print(f"📡 Starting Bot: {bot_id}")
                # كتابة كود البوت في ملف مؤقت
                with open(f"{bot_id}.py", "w") as f:
                    f.write(bot['code'])
                
                # تشغيل البوت
                p = subprocess.Popen(["python3", f"{bot_id}.py"])
                active_bots[bot_id] = p

        # إيقاف البوتات المتوقفة
        to_remove = []
        for b_id in list(active_bots.keys()):
            if b_id not in current_ids:
                print(f"🛑 Stopping Bot: {b_id}")
                active_bots[b_id].terminate()
                to_remove.append(b_id)
        
        for r in to_remove:
            del active_bots[r]
            
    except Exception as e:
        print(f"Error: {e}")
        
    time.sleep(10)
