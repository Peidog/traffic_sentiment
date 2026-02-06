import csv
import os
import re
from snownlp import SnowNLP
import jieba.analyse

# --- 路径处理 ---
# 获取当前脚本所在文件夹的绝对路径 (/home/hadoop/traffic_sentiment/analysis)
current_dir = os.path.dirname(os.path.abspath(__file__))

# 1. 设置输入路径 (跳出 analysis，进入 clean_data)
input_path = os.path.join(current_dir, '..', 'clean_data', 'comments_clean.txt.csv')

# 2. 设置输出文件夹路径 (跳出 analysis，进入 analysis_data)
output_dir = os.path.join(current_dir, '..', 'analysis_data')
output_path = os.path.join(output_dir, 'dwd_emotion.csv')

# --- 调试：在分析前确认一下文件到底在不在 ---
if not os.path.exists(input_path):
    print(f"错误：文件不存在！请检查路径：{os.path.abspath(input_path)}")
    # 如果还是报错，尝试直接列出上一级目录有什么，帮你排查
    print(f"上一级目录内容：{os.listdir(os.path.join(current_dir, '..'))}")
else:
    print(f"成功找到文件：{input_path}")
    
    emotion_counts = {'正面': 0, '中立': 0, '负面': 0}
    results = []

    try:
        # 使用 utf-8-sig 兼容带 BOM 的 CSV 文件
        with open(input_path, 'r', encoding='utf-8-sig') as f:
            # 你的文件分隔符是分号 ';'
            reader = csv.DictReader(f, delimiter=';')
            
            print("正在处理数据，请稍候...")
            for row in reader:
                # 兼容性取值：优先找 comment_id 和 comments 列
                keys = list(row.keys())
                cid = row.get('comment_id') or row[keys[0]]
                content = row.get('comments') or row[keys[2]]
                
                # 清洗数据
                line = re.sub(r'\[.*?\]', '', content)
                line = re.sub(r'<.*?>', '', line)
                line = line.strip()
                
                if line:
                    s = SnowNLP(line)
                    score = int(s.sentiments * 100)
                    
                    if score > 50: category = '正面'
                    elif score < 50: category = '负面'
                    else: category = '中立'
                    
                    emotion_counts[category] += 1
                    tags = jieba.analyse.extract_tags(line, topK=2)
                    keywords = ",".join(tags)
                    
                    results.append([cid, line, keywords, score, category])

        # 保存结果
        with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'review', 'keyword', 'score', 'category'])
            writer.writerows(results)

        print("\n" + "="*30)
        print("      分析任务成功完成")
        print("="*30)
        print(f"  正面: {emotion_counts['正面']}")
        print(f"  中立: {emotion_counts['中立']}")
        print(f"  负面: {emotion_counts['负面']}")
        print(f"  结果文件: {output_path}")

    except Exception as e:
        print(f"处理过程中出错: {e}")
