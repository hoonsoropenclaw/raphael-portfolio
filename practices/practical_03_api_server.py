#!/usr/bin/env python3
"""
學校行政 API 服務器 v1.0
功能：提供教師資料、會議室管理、行事曆查詢等 REST API
作者：拉斐爾學習系統
日期：2026-05-07
"""

from flask import Flask, jsonify, request, abort
from functools import wraps
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import hashlib
import time
import logging

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# ==================== 模擬資料庫 ====================

# 教師資料
TEACHERS_DB = {
    "T001": {
        "id": "T001",
        "name": "王小明",
        "department": "教務處",
        "subjects": ["數學", "資訊科技"],
        "email": "wangsm@school.edu.tw",
        "phone": "分機 201",
        "office": "教學大樓 3F 301",
        "status": "在職"
    },
    "T002": {
        "id": "T002",
        "name": "李小美",
        "department": "學務處",
        "subjects": ["輔導", "公民"],
        "email": "leelm@school.edu.tw",
        "phone": "分機 301",
        "office": "學務大樓 2F 201",
        "status": "在職"
    },
    "T003": {
        "id": "T003",
        "name": "陳志偉",
        "department": "總務處",
        "subjects": ["物理"],
        "email": "chencw@school.edu.tw",
        "phone": "分機 401",
        "office": "總務大樓 1F 101",
        "status": "在職"
    }
}

# 會議室資料
MEETING_ROOMS_DB = {
    "R001": {"id": "R001", "name": "第一會議室", "capacity": 30, "equipment": ["投影機", "白板", "視訊設備"]},
    "R002": {"id": "R002", "name": "第二會議室", "capacity": 15, "equipment": ["投影機", "白板"]},
    "R003": {"id": "R003", "name": "多功能教室", "capacity": 50, "equipment": ["投影機", "白板", "音響", "視訊設備"]},
}

# 行事曆（預約）
CALENDAR_DB = [
    {"id": "E001", "title": "校務會議", "room": "R001", "organizer": "T001", "date": "2026-05-10", "start": "09:00", "end": "12:00"},
    {"id": "E002", "title": "教務處週會", "room": "R002", "organizer": "T002", "date": "2026-05-10", "start": "14:00", "end": "16:00"},
    {"id": "E003", "title": "新生家長座談會", "room": "R003", "organizer": "T001", "date": "2026-05-15", "start": "10:00", "end": "12:00"},
]


# ==================== 認證裝飾器 ====================

def require_auth(f):
    """簡單的 API Key 認證"""
    @wraps(f)
    def decorated(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        # 簡化：任何非空 key 都接受
        if not api_key:
            abort(401, description="需要 API Key")
        return f(*args, **kwargs)
    return decorated


def rate_limit(f):
    """簡單的速率限制裝飾器"""
    requests_log = {}
    
    @wraps(f)
    def decorated(*args, **kwargs):
        client_ip = request.remote_addr or "unknown"
        now = time.time()
        
        # 清理舊記錄（只保留最近 60 秒）
        requests_log[client_ip] = [t for t in requests_log.get(client_ip, []) if now - t < 60]
        
        if len(requests_log.get(client_ip, [])) >= 30:  # 60秒內最多30次
            abort(429, description="請求太頻繁，請稍後再試")
        
        requests_log.setdefault(client_ip, []).append(now)
        return f(*args, **kwargs)
    return decorated


# ==================== API 端點 ====================

@app.route('/')
def index():
    """API 首頁"""
    return jsonify({
        "service": "學校行政 API",
        "version": "1.0",
        "endpoints": {
            "teachers": "/api/teachers",
            "rooms": "/api/rooms",
            "calendar": "/api/calendar",
            "health": "/api/health"
        }
    })


@app.route('/api/health')
def health():
    """健康檢查"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    })


# ---- 教師 API ----

@app.route('/api/teachers')
@rate_limit
def get_teachers():
    """取得所有教師列表"""
    teachers = list(TEACHERS_DB.values())
    return jsonify({
        "count": len(teachers),
        "teachers": teachers
    })


@app.route('/api/teachers/<teacher_id>')
@rate_limit
def get_teacher(teacher_id):
    """取得特定教師資料"""
    teacher = TEACHERS_DB.get(teacher_id)
    if not teacher:
        abort(404, description=f"教師 {teacher_id} 不存在")
    return jsonify(teacher)


@app.route('/api/teachers/search')
@rate_limit
def search_teachers():
    """搜尋教師"""
    keyword = request.args.get('q', '').lower()
    department = request.args.get('department', '')
    
    results = [
        t for t in TEACHERS_DB.values()
        if (keyword in t['name'].lower() or keyword in ' '.join(t['subjects']).lower())
        and (not department or t['department'] == department)
    ]
    
    return jsonify({
        "count": len(results),
        "results": results
    })


# ---- 會議室 API ----

@app.route('/api/rooms')
@rate_limit
def get_rooms():
    """取得所有會議室"""
    rooms = list(MEETING_ROOMS_DB.values())
    return jsonify({
        "count": len(rooms),
        "rooms": rooms
    })


@app.route('/api/rooms/<room_id>')
@rate_limit
def get_room(room_id):
    """取得特定會議室"""
    room = MEETING_ROOMS_DB.get(room_id)
    if not room:
        abort(404, description=f"會議室 {room_id} 不存在")
    return jsonify(room)


@app.route('/api/rooms/<room_id>/availability')
@rate_limit
def check_room_availability(room_id):
    """檢查會議室可用性"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    if room_id not in MEETING_ROOMS_DB:
        abort(404, description=f"會議室 {room_id} 不存在")
    
    # 找出該日期的預約
    bookings = [
        e for e in CALENDAR_DB
        if e['room'] == room_id and e['date'] == date
    ]
    
    return jsonify({
        "room": MEETING_ROOMS_DB[room_id],
        "date": date,
        "bookings": bookings,
        "available": len(bookings) == 0
    })


# ---- 行事曆 API ----

@app.route('/api/calendar')
@rate_limit
def get_calendar():
    """取得行事曆"""
    date_from = request.args.get('from', datetime.now().strftime('%Y-%m-%d'))
    date_to = request.args.get('to', (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'))
    
    events = [
        e for e in CALENDAR_DB
        if date_from <= e['date'] <= date_to
    ]
    
    return jsonify({
        "count": len(events),
        "events": events
    })


@app.route('/api/calendar', methods=['POST'])
@require_auth
@rate_limit
def create_event():
    """新增行事曆事件"""
    data = request.get_json()
    
    # 驗證必要欄位
    required = ['title', 'room', 'organizer', 'date', 'start', 'end']
    for field in required:
        if field not in data:
            abort(400, description=f"缺少必要欄位: {field}")
    
    # 檢查會議室是否存在
    if data['room'] not in MEETING_ROOMS_DB:
        abort(400, description=f"會議室 {data['room']} 不存在")
    
    # 生成新 ID
    new_id = f"E{len(CALENDAR_DB) + 1:03d}"
    
    event = {
        "id": new_id,
        **data
    }
    CALENDAR_DB.append(event)
    
    logger.info(f"新增事件: {event['title']} by {event['organizer']}")
    
    return jsonify({
        "success": True,
        "event": event
    }), 201


# ==================== 錯誤處理 ====================

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": "Bad Request", "message": str(e.description)}), 400

@app.errorhandler(401)
def unauthorized(e):
    return jsonify({"error": "Unauthorized", "message": str(e.description)}), 401

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not Found", "message": str(e.description)}), 404

@app.errorhandler(429)
def rate_limited(e):
    return jsonify({"error": "Too Many Requests", "message": str(e.description)}), 429

@app.errorhandler(500)
def server_error(e):
    logger.error(f"Server error: {e}")
    return jsonify({"error": "Internal Server Error", "message": "伺服器發生錯誤"}), 500


# ==================== 啟動 ====================

def main():
    """啟動 API 伺服器"""
    print("=" * 60)
    print("🏫 學校行政 API 服務器 v1.0")
    print("=" * 60)
    print("可用端點:")
    print("  GET  /api/teachers          - 取得所有教師")
    print("  GET  /api/teachers/<id>     - 取得特定教師")
    print("  GET  /api/teachers/search   - 搜尋教師")
    print("  GET  /api/rooms             - 取得所有會議室")
    print("  GET  /api/rooms/<id>        - 取得特定會議室")
    print("  GET  /api/rooms/<id>/availability - 檢查可用性")
    print("  GET  /api/calendar          - 取得行事曆")
    print("  POST /api/calendar          - 新增事件 (需 X-API-Key)")
    print("  GET  /api/health            - 健康檢查")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == '__main__':
    main()
