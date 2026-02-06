import time, calendar, traceback, csv, datetime
import requests, json

# ==== 配置 ====
user_id = '1976304153'  # ← 填你的博主ID
cookie = '_T_WM=78915022378; SCF=AieUF4Z7Ll5kO2g8STMByviamzcJgslJEtD9HkJ3YsgGNVLphXeetimPqSwKar_ZD-q1SK_cdEZUvqZbCIbAED0.; SUB=_2A25ESjaIDeRhGeBN6VQU9yrPyz-IHXVnJjZArDV6PUJbktANLROlkW1NRJ5a3xHC9BtW5KWSzdGsqn4vg_G5LKDN; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WhfzprDMxzapFiwhnhwaMSR5JpX5KzhUgL.Foq0eoqfS0B0ehe2dJLoIp-LxKqL1-zLBozLxK-LBK-L1hMEe.-t; SSOLoginState=1766737624; ALF=1769329624; WEIBOCN_FROM=1110003030; MLOGIN=1; XSRF-TOKEN=024f49; mweibo_short_token=af093688f4; M_WEIBOCN_PARAMS=fid%3D1005051976304153%26uicode%3D10000011'  # ← 你的微博cookie
output_csv = "blogs.csv"     # 输出文件名
years_limit = 6              # 只采集近 N 年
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
    return f"{year}-{mon}-{day}"

def is_recent(date_str, years=3):
    # date_str: "YYYY-MM-DD"
    blog_date = datetime.datetime.strptime(date_str, "%Y-%m-%d")
    limit_date = datetime.datetime.now() - datetime.timedelta(days=years*365)
    return blog_date >= limit_date

def get_partial_weibo(user_id, years_limit):
    all_blogs = []
    page = 1
    stop_flag = False
    while not stop_flag:
        json_data = post_req(user_id, page, retried_times=0)
        if json_data is None:
            print('已到最早页面或到底线，采集结束')
            break
        elif json_data == -1:
            print("本页访问多次失败，跳过")
            break
        else:
            for obj in json_data['data']['list']:
                result = extract_blog_fields(obj)
                if not result:
                    continue
                if is_recent(result["publish_time"], years=years_limit):
                    all_blogs.append(result)
                    print(f"采集微博 {result['blog_id']} 时间:{result['publish_time']} 点赞:{result['attitudes_count']} 评论:{result['comments_count']} 转发:{result['reposts_count']}")
                    # 这里打印正文内容（如较长可自行缩略）
                    print(result['text'][:60].replace('\n', ' ') + ('...' if len(result['text'])>60 else ''))
                else:
                    stop_flag = True
                    print('遇到超出时间限制的博文，提前结束')
                    break
            page += 1
            random_sleep()
    if all_blogs:
        save_to_csv(all_blogs, output_csv)
        print(f'所有博文已保存到 {output_csv}')
    else:
        print(f'未采集到任何博文，未写入csv')

def extract_blog_fields(obj):
    try:
        date_str = date_format(obj)
        text_raw = obj['text_raw']
        # 展开长微博
        if '<span class="expand">展开</span>' in obj['text']:
            mblogid = obj['mblogid']
            req = long_text_req(obj['user']['id'], mblogid)
            text_raw = req['data']['longTextContent']
        return {
            "blog_id": obj['id'],
            "publish_time": date_str,
            "text": text_raw,
            "attitudes_count": obj['attitudes_count'],
            "comments_count": obj['comments_count'],
            "reposts_count": obj['reposts_count'],
        }
    except Exception as e:
        print('处理博文异常：', e)
        traceback.print_exc()
        return None

def post_req(user_id, page, retried_times):
    headers = {
        'Host': 'weibo.com',
        'Referer': f'https://weibo.com/{user_id}?refer_flag=1001030103_',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:105.0) Gecko/20100101 Firefox/105.0',
        'Cookie': cookie,
    }
    params = {
        'uid': user_id,
        'page': page,
        'feature': 0,
    }
    if retried_times < 5:
        try:
            res = requests.get('https://weibo.com/ajax/statuses/mymblog', headers=headers, params=params).content.decode('UTF-8')
            json_data = json.loads(res)
            if json_data.get('data', {}).get('list'):
                return json_data
            else:
                return None
        except Exception as e:
            traceback.print_exc()
            random_sleep()
            retried_times += 1
            return post_req(user_id, page, retried_times)
    else:
        return -1

def long_text_req(bloggerID, mblogid):
    headers = {
        'Host': 'weibo.com',
        'Referer': f'https://weibo.com/{bloggerID}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:105.0) Gecko/20100101 Firefox/105.0',
        'Cookie': cookie,
    }
    res = requests.get('https://weibo.com/ajax/statuses/longtext?id=' + mblogid, headers=headers).content.decode('UTF-8')
    return json.loads(res)

def save_to_csv(all_blogs, filename):
    if not all_blogs: return
    keys = ["blog_id", "publish_time", "text", "attitudes_count", "comments_count", "reposts_count"]
    with open(filename, mode="w", encoding="utf-8-sig", newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=keys)
        writer.writeheader()
        for row in all_blogs:
            writer.writerow(row)

if __name__ == '__main__':
    get_partial_weibo(user_id, years_limit)