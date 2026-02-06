import requests
import csv
import time


def get_data(start_index):
    headers = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1 Edg/143.0.0.0',
        'Cookie': 'uid=CgqATmlSNMl0p0PGA2AVAg==; br-client=0d399d16-e055-43c2-84ec-9d861b0aa021; cookie_name=118.181.166.207.1766995259904277; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%2219b691f8d97f57-08bf29a644ad7d-4c657b58-1327104-19b691f8d98181d%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22%24device_id%22%3A%2219b691f8d97f57-08bf29a644ad7d-4c657b58-1327104-19b691f8d98181d%22%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfYW5vbnltb3VzX2lkIjoiMTliNjkxZjhkOTdmNTctMDhiZjI5YTY0NGFkN2QtNGM2NTdiNTgtMTMyNzEwNC0xOWI2OTFmOGQ5ODE4MWQiLCIkaWRlbnRpdHlfY29va2llX2lkIjoiMTliNjkxZmVjYTcxYjU1LTBhMjdiMzA2NDAzMTcxOC01NzA0MzEzZS00MDA3NjAtMTliNjkxZmVjYTgxMzZjIn0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%22%2C%22value%22%3A%22%22%7D%7D; br-session-2753=f74bb516-0431-4da1-9123-527b6bf84218|1767070714170|1767071438833|54'
    }
    params = {
        'start_index': start_index,
        'rn': '15'
    }
    url = 'https://m.chinaso.com/v5/general/v1/search?q=%E4%BA%A4%E9%80%9A'
    res = requests.get(url=url, headers=headers, params=params).json()
    # print(res)
    items = res['data']['data']
    # print(items)
    all_news = []

    for item in items:
        title = item['title']
        snippet = item['snippet']
        source = item['source']
        timestamp = item['timestamp']
        url = item['url']
        reporter = item.get('reporter')
        # print(title, snippet, source, timestamp, url, reporter)
        # break

        all_news.append([title, snippet, source, timestamp, url, reporter])
    time.sleep(1)
    return all_news

def init_csv():
    with open('news.csv', mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['title', 'snippet', 'source', 'timestamp', 'url', 'reporter'])

def save_csv(all_news): 
    with open('news.csv', mode='a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(all_news)

def main():
    # init_csv()
    for page in range(0,666):  
        start_index = page * 15
        all_news = get_data(start_index)
        if not all_news:  # 没有数据，提前退出
            print("没有更多新闻，停止爬取")
            break
        save_csv(all_news)
        print(f'已经爬取第{page + 1}页数据到CSV文件中')


if __name__ == "__main__":
    main()