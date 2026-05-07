#!/usr/bin/env python3
"""
LINE 通知系統 v1.0
功能：發送 LINE 訊息通知（會議提醒、緊急公告、系統警報）
作者：拉斐爾學習系統
日期：2026-05-07
"""

import requests
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LineNotifyLevel(Enum):
    """通知等級"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    URGENT = "urgent"


class LineNotifier:
    """LINE 通知類別"""
    
    BASE_URL = "https://notify-api.line.me/api/notify"
    
    def __init__(self, token: str = None):
        self.token = token or os.getenv("LINE_NOTIFY_TOKEN")
        self.session = requests.Session()
        if self.token:
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
    
    def send(
        self, 
        message: str, 
        level: LineNotifyLevel = LineNotifyLevel.INFO,
        sticker_package_id: int = None,
        sticker_id: int = None,
        image_fullsize: str = None,
        image_thumbnail: str = None
    ) -> Dict:
        """
        發送 LINE 訊息
        
        Args:
            message: 訊息內容（最多 1000 字）
            level: 通知等級（影響 emoji 前綴）
            sticker_package_id: LINE Sticker Package ID
            sticker_id: LINE Sticker ID
            image_fullsize: 圖片 URL（最大 240x240）
            image_thumbnail: 縮圖 URL（最大 240x240）
        
        Returns:
            API 回應結果
        """
        if not self.token:
            logger.warning("LINE Token 未設定，模擬發送")
            return {"status": 200, "模拟": True, "message": message}
        
        # 等級 emoji 前綴
        level_emoji = {
            LineNotifyLevel.INFO: "ℹ️",
            LineNotifyLevel.WARNING: "⚠️",
            LineNotifyLevel.ERROR: "❌",
            LineNotifyLevel.URGENT: "🚨"
        }
        
        # 組合訊息
        full_message = f"{level_emoji.get(level, '')} {message}"
        
        # 準備資料
        data = {"message": f"\n{full_message}"}
        
        if sticker_package_id and sticker_id:
            data["stickerPackageId"] = sticker_package_id
            data["stickerId"] = sticker_id
        
        files = {}
        if image_fullsize:
            data["imageFullsize"] = image_fullsize
        if image_thumbnail:
            data["imageThumbnail"] = image_thumbnail
        
        try:
            response = self.session.post(
                self.BASE_URL,
                data=data,
                files=files if files else None
            )
            
            result = response.json()
            
            if response.status_code == 200:
                logger.info(f"LINE 訊息發送成功: {message[:50]}...")
            else:
                logger.error(f"LINE 訊息發送失敗: {result}")
            
            return result
            
        except requests.RequestException as e:
            logger.error(f"LINE API 請求失敗: {e}")
            return {"status": 500, "error": str(e)}
    
    def send_meeting_reminder(
        self,
        meeting_title: str,
        date: str,
        time: str,
        location: str,
        attendees: List[str],
        agenda: str = None
    ) -> Dict:
        """發送會議提醒"""
        message = f"""
📅 會議提醒

【{meeting_title}】
📆 日期：{date}
🕐 時間：{time}
📍 地點：{location}
👥 出席：{', '.join(attendees)}
"""
        if agenda:
            message += f"\n📋 議程：\n{agenda}"
        
        message += "\n─────────────────\n💡 請準時出席"
        
        return self.send(
            message,
            level=LineNotifyLevel.INFO,
            sticker_package_id=11538,
            sticker_id=5162650  # Calendar sticker
        )
    
    def send_urgent_notification(
        self,
        title: str,
        content: str,
        action_url: str = None
    ) -> Dict:
        """發送緊急通知"""
        message = f"""
🚨 緊急通知

【{title}】
{content}
"""
        if action_url:
            message += f"\n🔗 詳情：{action_url}"
        
        return self.send(message, level=LineNotifyLevel.URGENT)
    
    def send_daily_summary(
        self,
        date: str,
        stats: Dict,
        alerts: List[str] = None
    ) -> Dict:
        """發送每日摘要"""
        message = f"""
📊 每日摘要 - {date}

✅ 今日完成：{stats.get('completed', 0)} 項
📋 待辦事項：{stats.get('pending', 0)} 項
⚠️ 異常提醒：{stats.get('warnings', 0)} 項
"""
        if alerts:
            message += "\n📌 重點提醒："
            for alert in alerts:
                message += f"\n  • {alert}"
        
        return self.send(message, level=LineNotifyLevel.INFO)
    
    def send_stock_alert(
        self,
        symbol: str,
        price: float,
        threshold: float,
        alert_type: str  # "high" or "low"
    ) -> Dict:
        """發送股票警示"""
        emoji = "🔴" if alert_type == "high" else "🟢"
        message = f"""
{emoji} 股票警示

{symbol}
💰 價格：${price}
📊 門檻：${threshold}
⏰ 時間：{datetime.now().strftime('%H:%M:%S')}
"""
        return self.send(message, level=LineNotifyLevel.WARNING)


# 便利函數
def send_line_message(message: str, token: str = None) -> Dict:
    """快速發送 LINE 訊息"""
    notifier = LineNotifier(token)
    return notifier.send(message)


def send_school_notification(
    title: str,
    content: str,
    level: LineNotifyLevel = LineNotifyLevel.INFO,
    token: str = None
) -> Dict:
    """發送學校通知"""
    notifier = LineNotifier(token)
    return notifier.send(f"【{title}】\n{content}", level=level)


# 測試程式
def main():
    """主程式 - 測試模式"""
    import os
    
    print("=" * 60)
    print("📱 LINE 通知系統 v1.0")
    print("=" * 60)
    
    notifier = LineNotifier()
    
    # 測試：發送一般訊息
    result = notifier.send(
        "🔧 這是測試訊息\n拉斐爾系統已啟動！",
        level=LineNotifyLevel.INFO
    )
    print(f"一般訊息: {result}")
    
    # 測試：發送會議提醒
    result = notifier.send_meeting_reminder(
        meeting_title="校務會議",
        date="2026年5月10日",
        time="上午9:00-12:00",
        location="第一會議室",
        attendees=["陳校長", "王主任", "李小美"],
        agenda="1. 預算審查\n2. 活動規劃"
    )
    print(f"會議提醒: {result}")
    
    # 測試：發送緊急通知
    result = notifier.send_urgent_notification(
        title="系統維護通知",
        content="將於今晚 22:00-24:00 進行系統更新，屆時服務將暫停。"
    )
    print(f"緊急通知: {result}")
    
    # 測試：發送股票警示
    result = notifier.send_stock_alert(
        symbol="AAPL",
        price=286.68,
        threshold=200,
        alert_type="high"
    )
    print(f"股票警示: {result}")
    
    # 測試：發送每日摘要
    result = notifier.send_daily_summary(
        date=datetime.now().strftime("%Y年%m月%d日"),
        stats={"completed": 15, "pending": 8, "warnings": 2},
        alerts=["會議延期通知", "系統更新提醒"]
    )
    print(f"每日摘要: {result}")
    
    print("\n✅ 測試完成！")


if __name__ == "__main__":
    import os
    main()
