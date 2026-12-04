#!/usr/bin/env python3
# Obsidian Vault Auto-Organizer - runs daily at 02:00 KST
# Organizes the 주식분석 vault according to specified rules

import os
import json
import re
from datetime import datetime, timedelta

# vault path
VAULT_ROOT = "/home/runner/work/khyo114/khyo114/주식분석"

# tickers mapped to categories
DOM_TICKERS = {
    "01_반도체_전자": ["005930", "000660", "373220", "006400", "035420", "035720", "046970", "011790"],
    "02_ETF_지수": ["252670"],
    "03_ETF_방산우주": ["453830"],
    "04_유통_소비재": ["225460"],
    "05_화학_소재": ["011790"],
    "06_자동차_모빌리티": ["005380"],
}

OVEREA_TICKERS = {
    "07_ETF_커버드콜": ["NVDY"],
    "08_미국주식": ["NVDA", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "AVGO", "AMD", "INTC", "CRM", "ORCL", "ADBE", "NFLX", "CSCO", "PEP", "COST", "TMUS", "V", "MA", "JPM", "BAC", "WMT", "HD", "PG", "JNJ", "UNH", "MRK", "ABBV", "PFE", "TMO", "ABT", "LLY", "BMY", "AMGN", "GILD", "ISRG"],
    "09_ETF_나스닥100": ["QQQ", "TQQQ"],
}

def get_ticker_dir(ticker):
    """Find which directory a ticker belongs to"""
    for category, tickers in DOM_TICKERS.items():
        if ticker in tickers:
            return f"01_국내/{category}"
    for category, tickers in OVEREA_TICKERS.items():
        if ticker in tickers:
            return f"02_해외/{category}"
    return None

def get_or_create_dir(*paths):
    """Get or create a directory, return full path"""
    full_path = os.path.join(VAULT_ROOT, *paths)
    os.makedirs(full_path, exist_ok=True)
    return full_path

def classify_stock(ticker):
    """Classify stock into domestic/overseas and category"""
    if ticker in DOM_TICKERS.values():
        for category, tickers in DOM_TICKERS.items():
            if ticker in tickers:
                return "domestic", category
    for category, tickers in OVEREA_TICKERS.items():
        if ticker in tickers:
            return "overseas", category
    return "unknown", None

def read_markdown(path):
    """Read markdown file, return content dict with frontmatter"""
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    result = {"content": content, "frontmatter": {}}
    
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter_text = parts[1]
            result["content"] = parts[2]
            for line in frontmatter_text.strip().split('\n'):
                if ':' in line:
                    key, _, value = line.partition(':')
                    result["frontmatter"][key.strip()] = value.strip()
    
    return result

def write_markdown(path, content, frontmatter=None):
    """Write markdown file with optional frontmatter"""
    if frontmatter:
        fm_lines = []
        for k, v in frontmatter.items():
            fm_lines.append(f"{k}: {v}")
        fm_block = '---\n' + '\n'.join(fm_lines) + '\n---'
        full_content = fm_block + '\n' + content
    else:
        full_content = content
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(full_content)

def add_numbering_prefix(content):
    """Add NN_ prefix to headings for numbering law"""
    lines = content.split('\n')
    new_lines = []
    level_counts = {i: 0 for i in range(1, 6)}
    
    for line in lines:
        match = re.match(r'^(#{1,6})\s+(.*)', line)
        if match:
            levels = len(match.group(1))
            heading_text = match.group(2)
            
            if levels <= 5:
                level_counts[levels] += 1
                nn_prefix = f"{levels:02d}_{level_counts[levels]:02d}_"
                new_lines.append(f"{match.group(1)} {nn_prefix}{heading_text}")
                continue
        new_lines.append(line)
    
    return '\n'.join(new_lines)

def add_tags_frontmatter(content):
    """Add automatic tag and frontmatter supplementation"""
    lines = content.split('\n')
    new_lines = []
    has_version = False
    has_status = False
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('version:'):
            has_version = True
        if stripped.startswith('status:'):
            has_status = True
        new_lines.append(line)
    
    if not has_version:
        for i, line in enumerate(new_lines):
            if line.startswith('#') and not any(c.isdigit() for c in line[1:3]):
                new_lines[i] = line + '\nversion: v1.0'
                has_version = True
                break
    
    if not has_status:
        for i, line in enumerate(new_lines):
            if line.startswith('version:'):
                new_lines[i] = line + '\nstatus: active'
                has_status = True
                break
    
    if not has_version and not has_status:
        new_lines.append('---')
        new_lines.append('version: v1.0')
        new_lines.append('status: active')
        new_lines.append('---')
    
    return '\n'.join(new_lines)

def create_bidirectional_links(content, vault_root):
    """Create [[wikilinks]] for stock tickers mentioned in content"""
    known_tickers = {
        "005930": "삼성전자", "000660": "SK하이닉스", "373220": "LG에너지솔루션",
        "006400": "삼성SDI", "035420": "NAVER", "035720": "카카오", "046970": "우리로",
        "011790": "SKC", "252670": "KODEX 200", "225460": "토박스코리아",
        "453830": "TIGER K방산우주",
        "NVDY": "NVDY", "NVDA": "NVDA", "AAPL": "AAPL", "MSFT": "MSFT",
        "GOOGL": "GOOGL", "AMZN": "AMZN", "META": "META", "TSLA": "TSLA",
        "AVGO": "AVGO", "AMD": "AMD", "INTC": "INTC", "CRM": "CRM", "ORCL": "ORCL",
        "ADBE": "ADBE", "NFLX": "NFLX", "CSCO": "CSCO", "PEP": "PEP", "COST": "COST",
        "TMUS": "TMUS", "V": "V", "MA": "MA", "JPM": "JPM", "BAC": "BAC",
        "WMT": "WMT", "HD": "HD", "PG": "PG", "JNJ": "JNJ", "UNH": "UNH",
        "MRK": "MRK", "ABBV": "ABBV", "PFE": "PFE", "TMO": "TMO", "ABT": "ABT",
        "LLY": "LLY", "BMY": "BMY", "AMGN": "AMGN", "GILD": "GILD", "ISRG": "ISRG",
        "QQQ": "QQQ", "TQQQ": "TQQQ"
    }
    
    lines = content.split('\n')
    new_lines = []
    
    for line in lines:
        new_line = line
        for ticker, name in known_tickers.items():
            pattern = r'\b' + re.escape(ticker) + r'\b'
            if re.search(pattern, new_line):
                # Replace with wikilink if not already a wikilink
                if not re.search(r'\[\[', new_line.split(ticker)[0][-20:]) if ticker in new_line else True:
                    new_line = re.sub(pattern, r'[[{}]]'.format(name), new_line)
        new_lines.append(new_line)
    
    return '\n'.join(new_lines)

def archive_old_reports():
    """Move old reports to 99 아카이브/99_종료종목 (99번 아카이브 규칙)"""
    archive_dir = os.path.join(VAULT_ROOT, "99_아카이브", "99_종료종목")
    os.makedirs(archive_dir, exist_ok=True)
    
    # Check all stock directories for old reports
    for root, dirs, files in os.walk(VAULT_ROOT):
        for d in dirs:
            d_path = os.path.join(root, d)
            for f in os.listdir(d_path):
                if f.endswith('.md') and f.startswith(tuple([t for t in ["005930", "000660", "011790", "252670", "453830"]])):
                    file_path = os.path.join(d_path, f)
                    # Check date in content
                    try:
                        with open(file_path, 'r', encoding='utf-8') as fh:
                            content = fh.read()
                        date_match = re.search(r'date:\s*["\']?(\d{4}-\d{2}-\d{2})["\']?', content)
                        if date_match:
                            report_date = datetime.strptime(date_match.group(1), "%Y-%m-%d")
                            # Archive if older than 30 days
                            if report_date < datetime.now() - timedelta(days=30):
                                # Move to archive
                                archive_path = os.path.join(archive_dir, f)
                                # Handle name collision
                                if os.path.exists(archive_path):
                                    base, ext = os.path.splitext(f)
                                    counter = 1
                                    while os.path.exists(os.path.join(archive_dir, f"{base}_{counter}{ext}")):
                                        counter += 1
                                    archive_path = os.path.join(archive_dir, f"{base}_{counter}{ext}")
                                
                                os.rename(file_path, archive_path)
                                print(f"  Archived: {file_path} -> {archive_path}")
                    except Exception as e:
                        pass

def organize_vault():
    """Main vault organization function - runs daily at 02:00 KST"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting Obsidian vault organization...")
    
    # Step 1: Archive old reports (99번 아카이브 규칙)
    archive_old_reports()
    
    # Step 2: Update master index with version management
    index_path = os.path.join(VAULT_ROOT, "00_마스터_인덱스.md")
    index_data = read_markdown(index_path)
    
    if index_data:
        fm = index_data.get("frontmatter", {})
        current_version = fm.get("version", "v1.0")
        
        # Version management: v1.0 -> v1.1
        match = re.match(r'v(\d+)\.(\d+)', current_version)
        if match:
            major, minor = int(match.group(1)), int(match.group(2))
            if current_version == "v1.0":
                fm["version"] = "v1.1"
            else:
                fm["version"] = f"v{major}.{minor + 1}"
        
        fm["date"] = datetime.now().strftime("%Y-%m-%d")
        fm["status"] = "active"
        
        fm_block = "---\n"
        for k, v in fm.items():
            fm_block += f"{k}: {v}\n"
        fm_block += "---\n"
        
        write_markdown(index_path, index_data["content"], fm)
    
    # Step 3: Process each stock and ensure proper structure
    all_tickers = []
    for domestic_category, tickers in DOM_TICKERS.items():
        for ticker in tickers:
            all_tickers.append(("domestic", ticker))
    for overseas_category, tickers in OVEREA_TICKERS.items():
        for ticker in tickers:
            all_tickers.append(("overseas", ticker))
    
    for ticker_type, ticker in all_tickers:
        dir_path = get_ticker_dir(ticker)
        if not dir_path:
            continue
        
        category = dir_path.split('/')[1]
        stock_dir = os.path.join(VAULT_ROOT, dir_path, ticker)
        os.makedirs(stock_dir, exist_ok=True)
        
        # Create/ensure individual stock report
        report_path = os.path.join(stock_dir, f"{ticker}_보고서.md")
        
        # Check for time-order exceptions (유동적 규칙)
        # If report exists, check if it needs updating based on date
        if os.path.exists(report_path):
            report_data = read_markdown(report_path)
            if report_data:
                date_match = re.search(r'date:\s*["\']?(\d{4}-\d{2}-\d{2})["\']?', report_data["content"])
                if date_match:
                    report_date = datetime.strptime(date_match.group(1), "%Y-%m-%d")
                    # Update if older than 7 days (유동적 규칙)
                    if report_date < datetime.now() - timedelta(days=7):
                        # Update the report with current date
                        report_data["content"] = add_numbering_prefix(report_data["content"])
                        report_data["content"] = add_tags_frontmatter(report_data["content"])
                        report_data["content"] = create_bidirectional_links(report_data["content"], VAULT_ROOT)
                        report_data["frontmatter"]["date"] = datetime.now().strftime("%Y-%m-%d")
                        report_data["frontmatter"]["version"] = report_data["frontmatter"].get("version", "v1.0")
                        # Increment version on update
                        vm = report_data["frontmatter"].get("version", "v1.0")
                        vm_match = re.match(r'v(\d+)\.(\d+)', vm)
                        if vm_match:
                            mv, mi = int(vm_match.group(1)), int(vm_match.group(2))
                            report_data["frontmatter"]["version"] = f"v{mv}.{mi + 1}"
                        write_markdown(report_path, report_data["content"], report_data["frontmatter"])
        
        # Create new report if doesn't exist
        if not os.path.exists(report_path):
            frontmatter = {
                "title": f"{ticker}_보고서",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "version": "v1.0",
                "ticker": ticker,
                "category": category
            }
            
            content = f"""# {ticker} 보고서

## 기본 정보
- **종목코드**: {ticker}
- **카테고리**: {category}
- **마켓**: KOSPI/KOSDAQ 또는 NASDAQ

## 펀더멘털 분석
*(분석 내용)*

## 기술적 분석
*(쌍굴파기 이중 볼린저밴드 상태)*

## 투자 포인트
- 매수 신호: Phase detection
- 목표가: 
- 손절가:

## 위험 요인
*(리스크 요인)*

---
version: v1.0
status: active
"""
            
            write_markdown(report_path, content, frontmatter)
        
        # Post-create: apply numbering, tags, and links
        if os.path.exists(report_path):
            report_data = read_markdown(report_path)
            if report_data:
                report_data["content"] = add_numbering_prefix(report_data["content"])
                report_data["content"] = add_tags_frontmatter(report_data["content"])
                report_data["content"] = create_bidirectional_links(report_data["content"], VAULT_ROOT)
                write_markdown(report_path, report_data["content"], report_data.get("frontmatter", {}))
    
    # Step 4: Ensure 5-level nesting rule across all markdown files
    for root, dirs, files in os.walk(VAULT_ROOT):
        for f in files:
            if f.endswith('.md'):
                filepath = os.path.join(root, f)
                try:
                    data = read_markdown(filepath)
                    if data:
                        # Ensure nesting doesn't exceed 5 levels
                        # This is handled by the numbering prefix addition above
                        # but we also flatten any 6+ level headings
                        data["content"] = ensure_5_level_nesting(data["content"])
                        write_markdown(filepath, data["content"], data.get("frontmatter", {}))
                except Exception as e:
                    print(f"  Error processing {filepath}: {e}")
    
    # Step 5: Update master index ticker links
    if os.path.exists(index_path):
        index_data = read_markdown(index_path)
        if index_data:
            content = index_data["content"]
            # Ensure all major tickers have wikilinks in index
            ticker_links = {
                "005930": "[[삼성전자/]]", "000660": "[[SK하이닉스/]]", "373220": "[[LG에너지솔루션/]]",
                "006400": "[[삼성SDI/]]", "035420": "[[NAVER/]]", "035720": "[[카카오/]]", "046970": "[[우리로/]]",
                "011790": "[[SKC/]]", "252670": "[[KODEX 200/]]", "225460": "[[토박스코리아/]]",
                "453830": "[[TIGER K방산우주/]]",
                "NVDY": "[[NVDY/]]", "NVDA": "[[NVDA/]]", "AAPL": "[[AAPL/]]", "MSFT": "[[MSFT/]]",
                "GOOGL": "[[GOOGL/]]", "AMZN": "[[AMZN/]]", "META": "[[META/]]", "TSLA": "[[TSLA/]]",
                "AVGO": "[[AVGO/]]", "AMD": "[[AMD/]]", "INTC": "[[INTC/]]", "CRM": "[[CRM/]]", "ORCL": "[[ORCL/]]",
                "ADBE": "[[ADBE/]]", "NFLX": "[[NFLX/]]", "CSCO": "[[CSCO/]]", "PEP": "[[PEP/]]", "COST": "[[COST/]]",
                "TMUS": "[[TMUS/]]", "V": "[[V/]]", "MA": "[[MA/]]", "JPM": "[[JPM/]]", "BAC": "[[BAC/]]",
                "WMT": "[[WMT/]]", "HD": "[[HD/]]", "PG": "[[PG/]]", "JNJ": "[[JNJ/]]", "UNH": "[[UNH/]]",
                "MRK": "[[MRK/]]", "ABBV": "[[ABBV/]]", "PFE": "[[PFE/]]", "TMO": "[[TMO/]]", "ABT": "[[ABT/]]",
                "LLY": "[[LLY/]]", "BMY": "[[BMY/]]", "AMGN": "[[AMGN/]]", "GILD": "[[GILD/]]", "ISRG": "[[ISRG/]]",
                "QQQ": "[[QQQ/]]", "TQQQ": "[[TQQQ/]]"
            }
            
            for ticker, link in ticker_links.items():
                if ticker not in content:
                    # Add to appropriate section - domestic or overseas
                    if ticker in DOM_TICKERS.values():
                        # Add to domestic section
                        section_marker = "## 🇰🇷 국내"
                    else:
                        section_marker = "## 🌍 해외"
                    
                    if section_marker in content and ticker not in content:
                        # Add after section header
                        content = content.replace(section_marker, f"{section_marker}\n{link}")
            
            fm = index_data.get("frontmatter", {})
            fm["date"] = datetime.now().strftime("%Y-%m-%d")
            fm_block = "---\n"
            for k, v in fm.items():
                fm_block += f"{k}: {v}\n"
            fm_block += "---\n"
            
            write_markdown(index_path, content, fm)
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Vault organization complete.")

def ensure_5_level_nesting(content):
    """Ensure content doesn't exceed 5 levels of heading nesting"""
    lines = content.split('\n')
    new_lines = []
    max_level_seen = 0
    
    for line in lines:
        match = re.match(r'^(#{1,6})\s', line)
        if match:
            level = len(match.group(1))
            max_level_seen = max(max_level_seen, level)
            # If would be level 6+, convert to body text or merge
            if level > 5:
                # Convert 6+ level to bold or italic in previous line
                # or just demote to 5 levels
                # Here: demote by removing one #
                new_line = line.replace(match.group(1), '#' * 5, 1)
                new_lines.append(new_line)
                continue
        new_lines.append(line)
    
    return '\n'.join(new_lines)

if __name__ == "__main__":
    organize_vault()