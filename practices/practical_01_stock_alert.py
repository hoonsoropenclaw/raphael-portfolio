#!/usr/bin/env python3
"""
股票價格監控警示系統 v1.0
功能：即時監控股票價格，超過/低於設定門檻時發送警報
作者：拉斐爾學習系統
日期：2026-05-07
"""

import yfinance as yf
import time
import logging
from datetime import datetime
from typing import List, Dict, Optional
import json
import os

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stock_alert.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class StockAlertSystem:
    """股票警示系統"""
    
    def __init__(self, config_path: str = "stock_config.json"):
        self.config_path = config_path
        self.stocks: List[Dict] = []
        self.load_config()
    
    def load_config(self) -> None:
        """載入設定檔"""
        default_config = {
            "stocks": [
                {"symbol": "AAPL", "high_threshold": 200, "low_threshold": 150, "name": "Apple"},
                {"symbol": "TSLA", "high_threshold": 300, "low_threshold": 200, "name": "Tesla"},
                {"symbol": "2330.TW", "high_threshold": 1000, "low_threshold": 800, "name": "台積電"},
            ],
            "check_interval": 60,  # 秒
            "enable_sound": True,
            "enable_email": False
        }
        
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.stocks = json.load(f).get("stocks", [])
            logger.info(f"已載入 {len(self.stocks)} 檔股票的設定")
        else:
            self.stocks = default_config["stocks"]
            self.save_config()
            logger.info("使用預設設定")
    
    def save_config(self) -> None:
        """儲存設定檔"""
        config = {"stocks": self.stocks}
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        logger.info("設定已儲存")
    
    def get_stock_price(self, symbol: str) -> Optional[Dict]:
        """取得股票報價"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.fast_info
            price = info.last_price
            prev_close = info.previous_close
            change = ((price - prev_close) / prev_close) * 100 if prev_close else 0
            
            return {
                "symbol": symbol,
                "price": round(price, 2),
                "prev_close": round(prev_close, 2),
                "change_percent": round(change, 2),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            logger.error(f"取得 {symbol} 報價失敗: {e}")
            return None
    
    def check_thresholds(self, quote: Dict, stock_config: Dict) -> List[str]:
        """檢查是否觸發門檻"""
        alerts = []
        price = quote["price"]
        
        if price >= stock_config.get("high_threshold", float('inf')):
            alerts.append(f"🔴 【高價警報】{quote['symbol']} 價格 ${price} 超過高點門檻 ${stock_config['high_threshold']}")
        
        if price <= stock_config.get("low_threshold", 0):
            alerts.append(f"🟢 【低價警報】{quote['symbol']} 價格 ${price} 低於低點門檻 ${stock_config['low_threshold']}")
        
        return alerts
    
    def run_once(self) -> None:
        """執行一次檢查"""
        logger.info("=" * 50)
        logger.info("開始股票價格檢查...")
        
        for stock in self.stocks:
            symbol = stock["symbol"]
            name = stock.get("name", symbol)
            
            quote = self.get_stock_price(symbol)
            if not quote:
                continue
            
            # 顯示報價
            emoji = "📈" if quote["change_percent"] > 0 else "📉"
            logger.info(f"{emoji} {name}({symbol}): ${quote['price']} ({quote['change_percent']:+.2f}%)")
            
            # 檢查門檻
            alerts = self.check_thresholds(quote, stock)
            for alert in alerts:
                logger.warning(alert)
        
        logger.info("檢查完成")
    
    def run_continuous(self, interval: int = 60) -> None:
        """持續監控"""
        logger.info(f"啟動持續監控模式（間隔 {interval} 秒）")
        logger.info(f"監控股票: {[s['symbol'] for s in self.stocks]}")
        
        try:
            while True:
                self.run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("監控已停止")


def main():
    """主程式"""
    print("=" * 50)
    print("📊 股票價格監控警示系統 v1.0")
    print("=" * 50)
    
    system = StockAlertSystem()
    
    # 測試模式：只執行一次
    system.run_once()
    
    # 生產模式：註解下面這行
    # system.run_continuous(interval=60)


if __name__ == "__main__":
    main()
