import pandas as pd
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
input_path = os.path.join(current_dir, '..', 'clean_data', 'news_clean.txt.csv')
output_dir = os.path.join(current_dir, '..', 'analysis_data')
output_file = os.path.join(output_dir, 'news_source_stats.csv')

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

try:
    # 修正点：使用 engine='python' 处理复杂文件，增加 on_bad_lines 跳过脏数据
    df = pd.read_csv(
        input_path, 
        sep=';', 
        encoding='utf-8', 
        engine='python', 
        on_bad_lines='skip' 
    )
    
    # 统计并清理空格
    df['source'] = df['source'].astype(str).str.strip()
    stats = df['source'].value_counts().reset_index()
    stats.columns = ['source', 'count']
    
    # 过滤掉可能的空值或无效来源
    stats = stats[stats['source'] != 'nan']
    
    stats.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"✅ 板块一完成：数据已存至 {output_file}")
except Exception as e:
    print(f"❌ 运行失败: {e}")
