import pandas as pd
import os

# 路径配置
current_dir = os.path.dirname(os.path.abspath(__file__))
blogs_path = os.path.join(current_dir, '..', 'clean_data', 'blogs_clean.txt.csv')
output_dir = os.path.join(current_dir, '..', 'analysis_data')
output_path = os.path.join(output_dir, 'blog_interaction_stats.csv')

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

try:
    # 1. 读取博文数据
    df_blogs = pd.read_csv(blogs_path, encoding='utf-8')
    
    # 2. 计算总互动量 (点赞+评论+转发)，用于筛选最热门的博文
    df_blogs['total_interaction'] = (
        df_blogs['attitudes_count'] + 
        df_blogs['comments_count'] + 
        df_blogs['reposts_count']
    )
    
    # 3. 筛选互动量最高的前 5 条博文
    # 如果博文总数不足5条，则显示全部
    top_5_blogs = df_blogs.nlargest(5, 'total_interaction')
    
    # 4. 提取关键字段：博文ID（或截取部分正文作为标签）、点赞、评论、转发
    # 为了方便展示，我们将正文 text 截取前 10 个字作为标题
    top_5_blogs['blog_label'] = top_5_blogs['text'].str.strip().str.replace('\n', '').str[:10] + "..."
    
    result_df = top_5_blogs[['blog_label', 'attitudes_count', 'comments_count', 'reposts_count']]
    
    # 5. 保存结果
    result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"成功：前五条热门博文的互动指标已保存至 {output_path}")
    print("\n数据预览：")
    print(result_df)

except Exception as e:
    print(f"运行出错: {e}")
