import pandas as pd
import jieba
import jieba.analyse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib
import os

# --- 自动路径获取 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'dwd_emotion.csv')

def train_model(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"未找到训练集: {path}")
    
    # 1. 加载数据
    df = pd.read_csv(path)
    df['review'] = df['review'].fillna(' ') 
    
    # 2. 构建纯机器学习流水线
    # TfidfVectorizer: 提取词频-逆文档频率特征
    # LogisticRegression: 逻辑回归分类器，处理多分类任务
    model = Pipeline([
        ('tfidf', TfidfVectorizer(
            tokenizer=jieba.lcut, 
            token_pattern=None,
            min_df=1,         # 保证低频词也能进入模型视角
            ngram_range=(1, 2) # 加入双词组特征，增强上下文理解能力
        )),
        ('clf', LogisticRegression(
            max_iter=2000, 
            multi_class='multinomial', 
            class_weight='balanced' # 自动处理样本不平衡问题
        ))
    ])
    
    # 3. 训练模型
    model.fit(df['review'].astype(str), df['category'])
    return model

def predict_sentiment(text, model):
    # A. 提取关键词 (基于 TF-IDF 权重)
    keywords = jieba.analyse.extract_tags(text, topK=3)
    
    # B. 纯模型预测情感分类
    category = model.predict([text])[0]
    
    # C. 计算模型预测的置信度分值
    probs = model.predict_proba([text])[0]
    score = int(max(probs) * 100)
    
    return {
        "keyword": "/".join(keywords),
        "score": score,
        "category": category
    }

if __name__ == "__main__":
    try:
        print("正在构建纯机器学习预测模型（基于全量样本学习）...")
        my_model = train_model(DATA_PATH)
        print("✅ 模型训练完成！")
        
        while True:
            comment = input("\n请输入评论 (输入 q 退出): ").strip()
            if comment.lower() == 'q': break
            if not comment: continue
                
            res = predict_sentiment(comment, my_model)
            print(f"【分类】 {res['category']} | 【分值】 {res['score']} | 【关键词】 {res['keyword']}")
            
    except Exception as e:
        print(f"❌ 运行错误: {e}")