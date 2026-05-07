#!/usr/bin/env python3
"""
學校文書自動產生器 v1.0
功能：批次產生會議記錄、教師在職證明、成績單等 Word 文件
作者：拉斐爾學習系統
日期：2026-05-07
"""

import os
import sys
from datetime import datetime
from typing import List, Dict, Optional
import logging

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 嘗試導入 docxtpl
try:
    from docxtpl import DocxTemplate
    from docx.shared import Pt, RGBColor, Inches, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    DOCXTPL_AVAILABLE = True
except ImportError:
    DOCXTPL_AVAILABLE = False
    logger.warning("docxtpl 未安裝，將使用模板檔案生成方式")


class SchoolDocumentGenerator:
    """學校文書自動產生器"""
    
    def __init__(self, template_dir: str = "templates", output_dir: str = "output"):
        self.template_dir = template_dir
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(template_dir, exist_ok=True)
        
        # 初始化內建模板
        self._init_builtin_templates()
    
    def _init_builtin_templates(self):
        """初始化內建模板（純文字版）"""
        self.templates = {
            "meeting_minutes": {
                "name": "會議記錄",
                "filename": "meeting_minutes.docx",
                "fields": ["meeting_title", "date", "time", "location", "chairman", 
                          "recorder", "attendees", "absentees", "agenda", "decisions", "next_meeting"]
            },
            "certificate": {
                "name": "在職證明",
                "filename": "certificate.docx",
                "fields": ["teacher_name", "teacher_id", "department", "position",
                          "issue_date", "reason", "valid_until"]
            },
            "transfer_letter": {
                "name": "調動通知書",
                "filename": "transfer_letter.docx",
                "fields": ["teacher_name", "from_department", "to_department",
                          "effective_date", "reason", "approved_by"]
            },
            "leave_application": {
                "name": "請假單",
                "filename": "leave_application.docx",
                "fields": ["teacher_name", "teacher_id", "department", "leave_type",
                          "start_date", "end_date", "days", "reason", " substitutes"]
            }
        }
    
    def generate_meeting_minutes(self, data: Dict, output_path: str = None) -> str:
        """產生會議記錄"""
        if not output_path:
            filename = f"會議記錄_{data.get('date', datetime.now().strftime('%Y%m%d'))}.docx"
            output_path = os.path.join(self.output_dir, filename)
        
        if DOCXTPL_AVAILABLE:
            return self._generate_with_docxtpl("meeting_minutes", data, output_path)
        else:
            return self._generate_plain_text("meeting_minutes", data, output_path)
    
    def generate_certificate(self, data: Dict, output_path: str = None) -> str:
        """產生在職證明"""
        if not output_path:
            filename = f"在職證明_{data.get('teacher_name', 'unknown')}_{datetime.now().strftime('%Y%m%d')}.docx"
            output_path = os.path.join(self.output_dir, filename)
        
        if DOCXTPL_AVAILABLE:
            return self._generate_with_docxtpl("certificate", data, output_path)
        else:
            return self._generate_plain_text("certificate", data, output_path)
    
    def generate_transfer_letter(self, data: Dict, output_path: str = None) -> str:
        """產生調動通知書"""
        if not output_path:
            filename = f"調動通知書_{data.get('teacher_name', 'unknown')}_{datetime.now().strftime('%Y%m%d')}.docx"
            output_path = os.path.join(self.output_dir, filename)
        
        if DOCXTPL_AVAILABLE:
            return self._generate_with_docxtpl("transfer_letter", data, output_path)
        else:
            return self._generate_plain_text("transfer_letter", data, output_path)
    
    def generate_leave_application(self, data: Dict, output_path: str = None) -> str:
        """產生請假單"""
        if not output_path:
            filename = f"請假單_{data.get('teacher_name', 'unknown')}_{datetime.now().strftime('%Y%m%d')}.docx"
            output_path = os.path.join(self.output_dir, filename)
        
        if DOCXTPL_AVAILABLE:
            return self._generate_with_docxtpl("leave_application", data, output_path)
        else:
            return self._generate_plain_text("leave_application", data, output_path)
    
    def _generate_with_docxtpl(self, template_key: str, data: Dict, output_path: str) -> str:
        """使用 docxtpl 生成文件"""
        template_path = os.path.join(self.template_dir, self.templates[template_key]["filename"])
        
        # 如果沒有模板，創建一個
        if not os.path.exists(template_path):
            logger.warning(f"模板不存在: {template_path}，將創建簡化版")
            return self._generate_plain_text(template_key, data, output_path)
        
        doc = DocxTemplate(template_path)
        context = {**data, "generated_date": datetime.now().strftime("%Y年%m月%d日")}
        doc.render(context)
        doc.save(output_path)
        
        logger.info(f"文件已生成: {output_path}")
        return output_path
    
    def _generate_plain_text(self, template_key: str, data: Dict, output_path: str) -> str:
        """生成純文字版文件（無模板時的替代方案）"""
        template = self.templates.get(template_key, {})
        name = template.get("name", template_key)
        
        content = []
        content.append("=" * 60)
        content.append(f"{name}")
        content.append("=" * 60)
        content.append(f"產生日期：{datetime.now().strftime('%Y年%m月%d日 %H:%M')}")
        content.append("-" * 60)
        
        # 根據模板類型格式化輸出
        if template_key == "meeting_minutes":
            content.append(f"會議名稱：{data.get('meeting_title', '')}")
            content.append(f"日    期：{data.get('date', '')}")
            content.append(f"時    間：{data.get('time', '')}")
            content.append(f"地    點：{data.get('location', '')}")
            content.append(f"主    席：{data.get('chairman', '')}")
            content.append(f"記    錄：{data.get('recorder', '')}")
            content.append(f"出席人員：{data.get('attendees', '')}")
            content.append(f"缺席人員：{data.get('absentees', '')}")
            content.append("")
            content.append("【議程】")
            content.append(data.get('agenda', ''))
            content.append("")
            content.append("【決議事項】")
            content.append(data.get('decisions', ''))
            content.append("")
            content.append(f"下次會議：{data.get('next_meeting', '')}")
        
        elif template_key == "certificate":
            content.append("")
            content.append("兹  證  明")
            content.append("")
            content.append(f"教師姓名：{data.get('teacher_name', '')}")
            content.append(f"教師編號：{data.get('teacher_id', '')}")
            content.append(f"服務單位：{data.get('department', '')}")
            content.append(f"職    稱：{data.get('position', '教師')}")
            content.append(f"發證日期：{data.get('issue_date', datetime.now().strftime('%Y年%m月%d日'))}")
            content.append(f"用    途：{data.get('reason', '')}")
            if data.get('valid_until'):
                content.append(f"有效期限：{data.get('valid_until', '')}")
            content.append("")
            content.append("以上資料特此證明")
            content.append("")
            content.append("                              學校名稱（蓋章）")
            content.append(f"                              {datetime.now().strftime('%Y年%m月%d日')}")
        
        elif template_key == "transfer_letter":
            content.append("")
            content.append("【人員調動通知書】")
            content.append("")
            content.append(f"教師姓名：{data.get('teacher_name', '')}")
            content.append(f"原 單 位：{data.get('from_department', '')}")
            content.append(f"新 單 位：{data.get('to_department', '')}")
            content.append(f"生效日期：{data.get('effective_date', '')}")
            content.append(f"調動原因：{data.get('reason', '')}")
            content.append(f"核定主管：{data.get('approved_by', '')}")
            content.append("")
            content.append("請  依  照  執  行")
            content.append("")
            content.append("                              學校名稱（蓋章）")
            content.append(f"                              {datetime.now().strftime('%Y年%m月%d日')}")
        
        elif template_key == "leave_application":
            content.append("")
            content.append("【請  假  單】")
            content.append("")
            content.append(f"教師姓名：{data.get('teacher_name', '')}")
            content.append(f"教師編號：{data.get('teacher_id', '')}")
            content.append(f"服務單位：{data.get('department', '')}")
            content.append(f"假別：{data.get('leave_type', '')}")
            content.append(f"請假期間：{data.get('start_date', '')} 至 {data.get('end_date', '')}")
            content.append(f"共  {data.get('days', '')}  天")
            content.append(f"請假原因：{data.get('reason', '')}")
            content.append(f"職務代理人：{data.get('substitutes', '')}")
            content.append("")
            content.append("-" * 40)
            content.append("申請人：___________    主任：___________    校長：___________")
        
        content.append("=" * 60)
        
        # 寫入純文字檔案
        txt_path = output_path.replace('.docx', '.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(content))
        
        logger.info(f"文件已生成（純文字版）: {txt_path}")
        return txt_path
    
    def batch_generate(self, documents: List[Dict]) -> List[str]:
        """批次產生文件"""
        results = []
        
        for doc in documents:
            doc_type = doc.get('type')
            data = doc.get('data', {})
            output_path = doc.get('output_path')
            
            try:
                if doc_type == 'meeting_minutes':
                    path = self.generate_meeting_minutes(data, output_path)
                elif doc_type == 'certificate':
                    path = self.generate_certificate(data, output_path)
                elif doc_type == 'transfer_letter':
                    path = self.generate_transfer_letter(data, output_path)
                elif doc_type == 'leave_application':
                    path = self.generate_leave_application(data, output_path)
                else:
                    logger.error(f"未知文件類型: {doc_type}")
                    continue
                
                results.append(path)
                
            except Exception as e:
                logger.error(f"生成文件失敗: {e}")
                continue
        
        return results


def main():
    """主程式"""
    print("=" * 60)
    print("📄 學校文書自動產生器 v1.0")
    print("=" * 60)
    
    generator = SchoolDocumentGenerator()
    
    # 測試：產生會議記錄
    meeting_data = {
        "meeting_title": "校務會議",
        "date": "2026年5月10日",
        "time": "上午9:00-12:00",
        "location": "第一會議室",
        "chairman": "陳校長",
        "recorder": "王小明",
        "attendees": "全體教師及行政人員",
        "absentees": "李大同（請假）",
        "agenda": "1. 校務報告\n2. 財務預算審查\n3. 校舍修建討論\n4. 暑期活動規劃",
        "decisions": "1. 通過下半年度預算案\n2. 同意新建圖書館計畫\n3. 暑期營隊暫停辦理",
        "next_meeting": "2026年6月10日上午9:00"
    }
    
    meeting_path = generator.generate_meeting_minutes(meeting_data)
    print(f"✓ 會議記錄已產生: {meeting_path}")
    
    # 測試：產生在職證明
    cert_data = {
        "teacher_name": "王小明",
        "teacher_id": "T001",
        "department": "教務處",
        "position": "資訊組長",
        "issue_date": "2026年5月7日",
        "reason": "報考在職研究所",
        "valid_until": "2026年8月31日"
    }
    
    cert_path = generator.generate_certificate(cert_data)
    print(f"✓ 在職證明已產生: {cert_path}")
    
    # 測試：產生請假單
    leave_data = {
        "teacher_name": "李小美",
        "teacher_id": "T002",
        "department": "學務處",
        "leave_type": "公假",
        "start_date": "2026年5月15日",
        "end_date": "2026年5月17日",
        "days": 3,
        "reason": "參加教育部研習營",
        "substitutes": "張曉華"
    }
    
    leave_path = generator.generate_leave_application(leave_data)
    print(f"✓ 請假單已產生: {leave_path}")
    
    print("\n批次產生完成！")
    
    # 列出輸出目錄
    print(f"\n輸出目錄: {generator.output_dir}")
    for f in os.listdir(generator.output_dir):
        print(f"  - {f}")


if __name__ == "__main__":
    main()
