import requests
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from bs4 import BeautifulSoup
import os
import time
from datetime import datetime

# --------------------------
# 1. 环境配置
# --------------------------
os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


# --------------------------
# 2. 数据爬取模块（起点中文网武侠仙侠榜）
# --------------------------
def crawl_qidian_wuxia():
    """爬取起点中文网武侠仙侠分类人气榜（100条数据）"""
    url = "https://www.qidian.com/rank/wuxia/"  # 武侠仙侠人气榜
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Referer": "https://www.qidian.com/",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
    }

    # 获取榜单页面
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")
        book_list = soup.find_all("li", class_="rank-item")[:100]  # 取前100本
    except Exception as e:
        print(f"榜单页请求失败: {e}")
        return []

    wuxia_books = []
    for idx, book in enumerate(book_list, start=1):
        try:
            # 基础字段
            book_link = book.find("a", class_="book-img")["href"]
            book_id = book_link.split("/")[-1].split(".")[0]  # 提取唯一ID
            book_name = book.find("h2", class_="book-title").text.strip()
            author = book.find("a", class_="name").text.strip()
            book_type = "武侠仙侠"  # 固定分类

            # 进入书籍详情页获取更新信息
            time.sleep(2)  # 延迟2秒，避免反爬
            detail_url = f"https://www.qidian.com{book_link}"
            detail_resp = requests.get(detail_url, headers=headers, timeout=5)
            detail_resp.encoding = "utf-8"
            detail_soup = BeautifulSoup(detail_resp.text, "html.parser")

            # 提取更新时间和状态
            update_info = detail_soup.find("p", class_="update-time").text.strip()
            update_time = update_info.split("：")[-1].strip()
            status = detail_soup.find("p", class_="tag").find_all("span")[-1].text.strip()

            # 存入列表
            wuxia_books.append({
                "唯一标识ID": book_id,
                "排名": idx,
                "书名": book_name,
                "作者": author,
                "分类": book_type,
                "更新时间": update_time,
                "状态": status,
                "来源链接": detail_url
            })
            print(f"爬取完成: 第{idx}本《{book_name}》")
        except Exception as e:
            print(f"第{idx}本爬取失败: {e}")
            continue

    print(f"\n最终爬取 {len(wuxia_books)} 条有效数据")
    return wuxia_books


# --------------------------
# 3. 数据存储模块（CSV+JSON）
# --------------------------
def save_data(data):
    df = pd.DataFrame(data)
    df.to_csv("data/qidian_wuxia.csv", index=False, encoding="utf-8-sig")
    df.to_json("data/qidian_wuxia.json", orient="records", force_ascii=False, indent=2)
    print("\n数据已保存至 data 文件夹")
    return df


# --------------------------
# 4. 数据分析模块（匹配作业要求）
# --------------------------
def analyze_data(df):
    print("\n=== 数据分析结果 ===")

    # 1. 分布分析：书籍状态分布
    status_dist = df["状态"].value_counts()
    print("\n【书籍状态分布】")
    print(status_dist)

    # 2. 排行分析：作者作品数量TOP10
    author_top10 = df["作者"].value_counts().head(10)
    print("\n【作者作品数量TOP10】")
    print(author_top10)

    # 3. 时间分布：近7天更新书籍数量
    df["更新时间"] = pd.to_datetime(df["更新时间"], errors="coerce")
    recent_7d = df[df["更新时间"] >= datetime.now() - pd.Timedelta(days=7)].shape[0]
    print(f"\n【近7天更新书籍数量】: {recent_7d} 本")

    return status_dist, author_top10


# --------------------------
# 5. 可视化模块（词云+3种图表）
# --------------------------
def visualize_data(df, status_dist, author_top10):
    # 图1：书籍状态分布饼图
    plt.figure(figsize=(8, 6))
    plt.pie(status_dist.values, labels=status_dist.index, autopct="%1.1f%%", colors=["#1f77b4", "#ff7f0e", "#2ca02c"])
    plt.title("起点武侠仙侠书籍状态分布", fontsize=14)
    plt.tight_layout()
    plt.savefig("charts/status_pie.png", dpi=100)
    plt.close()

    # 图2：作者作品数量TOP10柱状图
    plt.figure(figsize=(10, 6))
    plt.bar(author_top10.index, author_top10.values, color="#ff7f0e")
    plt.title("作者作品数量TOP10", fontsize=14)
    plt.xlabel("作者", fontsize=12)
    plt.ylabel("作品数量", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig("charts/author_top10_bar.png", dpi=100)
    plt.close()

    # 图3：书名词云图
    text = " ".join(df["书名"].tolist())
    wc = WordCloud(
        font_path="simhei.ttf",
        width=800, height=400,
        background_color="white"
    ).generate(text)
    plt.figure(figsize=(12, 6))
    plt.imshow(wc)
    plt.axis("off")
    plt.title("武侠仙侠书籍名称词云", fontsize=14)
    plt.tight_layout()
    plt.savefig("charts/book_wordcloud.png", dpi=100)
    plt.close()

    # 图4：更新时间分布直方图
    plt.figure(figsize=(10, 6))
    df["更新时间"].dt.to_period("M").value_counts().sort_index().plot(kind="bar", color="#1f77b4")
    plt.title("书籍更新月份分布", fontsize=14)
    plt.xlabel("月份", fontsize=12)
    plt.ylabel("书籍数量", fontsize=12)
    plt.tight_layout()
    plt.savefig("charts/update_month_bar.png", dpi=100)
    plt.close()

    print("\n可视化图表已保存至 charts 文件夹")


# --------------------------
# 主流程运行
# --------------------------
if __name__ == "__main__":
    data = crawl_qidian_wuxia()
    if not data:
        exit()
    df = save_data(data)
    status_dist, author_top10 = analyze_data(df)
    visualize_data(df, status_dist, author_top10)
    print("\n=== 全流程完成 ===")