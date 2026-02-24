import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from wordcloud import WordCloud
import jieba
import os

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False

# 创建charts文件夹
os.makedirs('charts', exist_ok=True)

# 读取数据
df = pd.read_csv('data/songs.csv')
print(f'读取数据成功，共 {len(df)} 条')

# ==================
# 图1：柱状图
# ==================
top10 = df.head(10)

plt.figure(figsize=(12, 6))
plt.bar(top10['song_name'], top10['duration_sec'], color='steelblue')
plt.title('热歌榜Top10 歌曲时长对比', fontsize=16)
plt.xlabel('歌曲名称')
plt.ylabel('时长（秒）')
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.savefig('charts/bar_chart.png', dpi=150)
plt.close()
print('柱状图已保存')

# ==================
# 图2：饼图
# ==================
bins = [0, 180, 240, 300, 999]
labels = ['3分钟以下', '3-4分钟', '4-5分钟', '5分钟以上']
df['时长区间'] = pd.cut(df['duration_sec'], bins=bins, labels=labels)
counts = df['时长区间'].value_counts()

plt.figure(figsize=(8, 8))
plt.pie(counts.values,
        labels=counts.index,
        autopct='%1.1f%%',
        startangle=90)
plt.title('热歌榜歌曲时长区间分布', fontsize=16)
plt.tight_layout()
plt.savefig('charts/pie_chart.png', dpi=150)
plt.close()
print('饼图已保存')

# ==================
# 图3：折线图
# ==================
plt.figure(figsize=(14, 5))
plt.plot(df['rank'], df['duration_sec'],
         color='orange', linewidth=1.2, label='歌曲时长')
plt.axhline(df['duration_sec'].mean(),
            color='red', linestyle='--', label='平均时长')
plt.title('热歌榜排名与歌曲时长趋势', fontsize=16)
plt.xlabel('榜单排名')
plt.ylabel('时长（秒）')
plt.legend()
plt.tight_layout()
plt.savefig('charts/line_chart.png', dpi=150)
plt.close()
print('折线图已保存')

# ==================
# 图4：词云图
# ==================
text = ' '.join(df['song_name'].tolist())
words = ' '.join(jieba.cut(text))

wc = WordCloud(
    font_path='C:/Windows/Fonts/simhei.ttf',
    width=800,
    height=400,
    background_color='white',
    max_words=80
)
wc.generate(words)
wc.to_file('charts/wordcloud.png')
print('词云图已保存')

print('\n全部完成！4张图表已保存到 charts/ 文件夹')