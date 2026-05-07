#!/usr/bin/env python3
"""
GitHub Trending 爬蟲系統 v1.0
功能：自動抓取 GitHub 熱門專案，分析技術趨勢
作者：拉斐爾學習系統
日期：2026-05-07
"""

import asyncio
from datetime import datetime
from typing import List, Dict, Optional
import json
import logging

# 嘗試導入 playwright
try:
    from playwright.async_api import async_playwright, Page
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GitHubTrendingScraper:
    """GitHub Trending 爬蟲"""
    
    def __init__(self):
        self.base_url = "https://github.com/trending"
        self.results: List[Dict] = []
    
    async def scrape_page(self, page: Page, language: str = None) -> List[Dict]:
        """爬取單頁熱門專案"""
        url = self.base_url
        if language:
            url = f"{self.base_url}/{language}"
        
        logger.info(f"正在爬取: {url}")
        await page.goto(url, wait_until="networkidle", timeout=30000)
        
        # 等待熱門列表載入
        await page.wait_for_selector("article.Box-row", timeout=10000)
        
        # 擷取專案資訊
        projects = await page.query_selector_all("article.Box-row")
        results = []
        
        for project in projects:
            try:
                # 專案名稱
                title_elem = await project.query_selector("h2 a")
                full_name = await title_elem.inner_text() if title_elem else ""
                full_name = " ".join(full_name.split())  # 去除空白
                
                # 描述
                desc_elem = await project.query_selector("p.color-fg-muted")
                description = await desc_elem.inner_text() if desc_elem else ""
                description = " ".join(description.split())
                
                # 程式語言
                lang_elem = await project.query_selector("span[itemprop='programmingLanguage']")
                language = await lang_elem.inner_text() if lang_elem else "Unknown"
                
                # Stars 和 Forks
                stats = await project.query_selector_all("a.Link--muted")
                stars = forks = "0"
                for stat in stats:
                    text = await stat.inner_text()
                    if "star" in text.lower():
                        stars = text.strip()
                    elif "fork" in text.lower():
                        forks = text.strip()
                
                # 今日 stars
                today_stars = ""
                star_today = await project.query_selector("span.d-inline-block.float-sm-right")
                if staroday := await project.query_selector("span.float-sm-right"):
                    today_stars = await star_today.inner_text() if star_today else ""
                
                results.append({
                    "name": full_name,
                    "description": description,
                    "language": language,
                    "stars": stars,
                    "forks": forks,
                    "today_stars": today_stars,
                    "url": f"https://github.com/{full_name.replace(' ', '')}",
                    "scraped_at": datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.error(f"解析專案失敗: {e}")
                continue
        
        return results
    
    async def scrape_all(self, languages: List[str] = None) -> Dict:
        """爬取多語言熱門"""
        if not PLAYWRIGHT_AVAILABLE:
            logger.error("Playwright 未安裝")
            return {}
        
        all_results = {}
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            # 爬取全部
            logger.info("正在爬取 GitHub Trending（全部語言）...")
            all_results["all"] = await self.scrape_page(page)
            
            # 爬取特定語言
            if languages:
                for lang in languages:
                    logger.info(f"正在爬取 {lang}...")
                    all_results[lang] = await self.scrape_page(page, language=lang.lower())
                    await asyncio.sleep(2)  # 避免請求過快
            
            await browser.close()
        
        return all_results
    
    def save_results(self, results: Dict, filepath: str = "github_trending.json") -> None:
        """儲存結果"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        logger.info(f"結果已儲存至 {filepath}")
    
    def print_results(self, results: Dict) -> None:
        """格式化輸出"""
        print("\n" + "=" * 80)
        print("🐙 GitHub Trending 熱門專案")
        print("=" * 80)
        
        for category, projects in results.items():
            print(f"\n📂 {category.upper()} ({len(projects)} 個專案)")
            print("-" * 80)
            
            for i, proj in enumerate(projects[:10], 1):  # 只顯示前10
                print(f"{i:2}. {proj['name']}")
                print(f"    📝 {proj['description'][:60]}...")
                print(f"    ⭐ {proj['stars']} | 🍴 {proj['forks']} | 🐍 {proj['language']}")
                print()


async def main():
    """主程式"""
    print("=" * 80)
    print("🐙 GitHub Trending 爬蟲系統 v1.0")
    print("=" * 80)
    
    scraper = GitHubTrendingScraper()
    
    # 爬取熱門
    results = await scraper.scrape_all(languages=["Python", "JavaScript", "TypeScript"])
    
    # 顯示結果
    scraper.print_results(results)
    
    # 儲存
    scraper.save_results(results)
    
    # 統計分析
    print("\n📊 技術趨勢分析")
    print("-" * 40)
    lang_count = {}
    for category, projects in results.items():
        for proj in projects:
            lang = proj['language']
            lang_count[lang] = lang_count.get(lang, 0) + 1
    
    for lang, count in sorted(lang_count.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {lang}: {count} 個專案")


if __name__ == "__main__":
    if PLAYWRIGHT_AVAILABLE:
        asyncio.run(main())
    else:
        print("❌ Playwright 未安裝，正在安裝...")
        import subprocess
        subprocess.run(["pip", "install", "playwright", "--break-system-packages", "-q"])
        subprocess.run(["playwright", "install", "chromium"])
        print("✅ 安裝完成，請重新執行")
