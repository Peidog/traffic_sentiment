import time, calendar, traceback, csv, datetime
import requests, json

# ==== 配置 ====
cookie = '_T_WM=78915022378; SCF=AieUF4Z7Ll5kO2g8STMByviamzcJgslJEtD9HkJ3YsgGNVLphXeetimPqSwKar_ZD-q1SK_cdEZUvqZbCIbAED0.; SUB=_2A25ESjaIDeRhGeBN6VQU9yrPyz-IHXVnJjZArDV6PUJbktANLROlkW1NRJ5a3xHC9BtW5KWSzdGsqn4vg_G5LKDN; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WhfzprDMxzapFiwhnhwaMSR5JpX5KzhUgL.Foq0eoqfS0B0ehe2dJLoIp-LxKqL1-zLBozLxK-LBK-L1hMEe.-t; SSOLoginState=1766737624; ALF=1769329624; WEIBOCN_FROM=1110003030; MLOGIN=1; XSRF-TOKEN=024f49; mweibo_short_token=af093688f4; M_WEIBOCN_PARAMS=fid%3D1005051976304153%26uicode%3D10000011'  # ← 你的微博cookie
blog_csv = 'blogs_list.csv'       # 你的微博csv路径（需含 'blog_id'）
output_csv = 'comments.csv'  # 评论输出csv路径
years_limit = 3              # 只采集近N年的评论
# =============

def random_sleep(mu=1, sig=0.4):
    import random
    sec = random.normalvariate(mu, sig)
    if sec <= 0:
        sec = mu
    time.sleep(sec)

def date_format(obj):
    date_split = obj['created_at'].split(' ')
    year = date_split[5]
    mon = str(list(calendar.month_abbr).index(date_split[1])).zfill(2)
    day = date_split[2].zfill(2)
    hour = obj['created_at'].split(' ')[3]
    return f"{year}-{mon}-{day} {hour}"

def is_recent(date_str, years=3):
    # date_str: "2023-06-01 12:30:00"
    dt = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    limit_dt = datetime.datetime.now() - datetime.timedelta(days=years*365)
    return dt >= limit_dt

def fetch_blogs_from_csv():
    blogs = []
    with open(blog_csv, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            blogs.append((row['blog_id'], row.get('id_blogger', '')))
    return blogs

def post_comment_data(user_id, post_id, collector):
    headers = {
        'Host': 'weibo.com',
        'Referer': f'https://weibo.com/{user_id}?refer_flag=1001030103_',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:105.0) Gecko/20100101 Firefox/105.0',
        'Cookie': cookie,
    }
    params = {
        'id': post_id,
        'is_show_bulletin': 2,
        'count': 20,
        'flow': 1,
    }
    try:
        res = requests.get('https://weibo.com/ajax/statuses/buildComments', headers=headers, params=params).content.decode('UTF-8')
        json_data = json.loads(res)
        for obj in json_data.get('data', []):
            if store_comment(obj, post_id, collector):
                pass
        if json_data.get('max_id', 0) != 0:
            random_sleep()
            post_comment_data_rest(user_id, post_id, json_data['max_id'], collector)
    except Exception as e:
        print(f'获取评论出错 {post_id}: {e}')
        traceback.print_exc()

def post_comment_data_rest(user_id, post_id, max_id, collector):
    headers = {
        'Host': 'weibo.com',
        'Referer': f'https://weibo.com/{user_id}?refer_flag=1001030103_',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:105.0) Gecko/20100101 Firefox/105.0',
        'Cookie': cookie,
    }
    params = {
        'flow': 1,
        'id': post_id,
        'is_show_bulletin': 2,
        'count': 20,
        'max_id': max_id,
    }
    try:
        res = requests.get('https://weibo.com/ajax/statuses/buildComments', headers=headers, params=params).content.decode('UTF-8')
        json_data = json.loads(res)
        for obj in json_data.get('data', []):
            if store_comment(obj, post_id, collector):
                pass
        if json_data.get('max_id', 0) != 0:
            random_sleep()
            post_comment_data_rest(user_id, post_id, json_data['max_id'], collector)
    except Exception as e:
        print(f'获取评论（翻页）出错 {post_id}: {e}')
        traceback.print_exc()

def store_comment(obj, post_id, collector):
    try:
        user_json = obj.get('user', {})
        if not user_json or not obj.get('id'):
            return False
        created_dt = date_format(obj)
        # 补全空缺的时分秒
        if len(created_dt) == 10:
            created_dt += " 00:00:00"
        if not is_recent(created_dt, years_limit):
            return False
        row = {
            "comment_id": obj['id'],
            "blog_id": post_id,
            "comment_text": obj.get('text', ''),
            "created_at": created_dt,
            "user_name": user_json.get('screen_name', ''),
            "user_followers": user_json.get('followers_count', 0),
        }
        collector.append(row)
        print(f"采集评论: {row['comment_text'][:30]} ... ({row['created_at']})")
        return True
    except Exception as e:
        print(f"采集评论异常 blogid={post_id}", e)
        traceback.print_exc()
        return False

def save_to_csv(rows, filename):
    if not rows: return
    keys = [
        "comment_id", "blog_id", "comment_text", "created_at", "user_name", "user_followers"
    ]
    with open(filename, mode="w", encoding="utf-8-sig", newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=keys)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

if __name__ == '__main__':
    blogs = fetch_blogs_from_csv()
    print(f'共{len(blogs)}条博文，将采集全部评论')
    all_comments = []
    for blog_id, blogger_id in blogs:
        print(f'采集博文 {blog_id} 的评论...')
        post_comment_data(blogger_id, blog_id, all_comments)
        print(f'完成 {blog_id} 的评论采集')
        random_sleep(1, 0.5)
    save_to_csv(all_comments, output_csv)
    print(f'所有评论已保存到 {output_csv}')