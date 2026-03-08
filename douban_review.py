import requests          # 用于发送HTTP请求，获取网页内容
from lxml import etree   # 用于解析HTML，使用XPath提取数据
import re                # 用于正则表达式，清理文本中的空白字符

# 设置请求头，模拟浏览器访问，避免被服务器拒绝
headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'max-age=0',
    'priority': 'u=0, i',
    'referer': 'https://cn.bing.com/',                
    'sec-ch-ua': '"Not:A-Brand";v="99", "Microsoft Edge";v="145", "Chromium";v="145"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'cross-site',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0',
}

url = 'https://movie.douban.com/review/best/'               # 豆瓣电影最受欢迎的影评列表页面
response = requests.get(url, headers=headers)               # 发送GET请求获取页面内容
html = etree.HTML(response.text)                             # 将返回的HTML文本解析为可XPath操作的树结构

# 选取所有影评的主体信息块（class为"main-bd"的div），每个块对应一篇影评的概览
items = html.xpath('//div[@class="main-bd"]')

infos = []                                                   # 用于存储所有影评的标题和完整内容

for item in items:
    info = {}                                                # 单个影评的信息字典

    # 提取影评标题：位于h2标签内的a标签的文本内容，取第一个（XPath返回列表）
    info['title'] = item.xpath('.//h2/a/text()')[0]

    # 提取影评的ID：位于class为"review-short"的div中，属性data-rid的值
    id = item.xpath('.//div[@class="review-short"]/@data-rid')[0]

    # 构造获取完整影评内容的API URL（注意原URL中多了一个“]”，应为：https://movie.douban.com/j/review/{id}/full?ck=KvKX）
    review_url = f'https://movie.douban.com/j/review/{id}/full?ck=KvKX'

    # 发送请求获取JSON格式的完整影评内容
    response = requests.get(review_url, headers=headers)
    body = response.json()['body']                           # 从JSON中取出body字段（HTML片段）

    # 将body（HTML片段）解析为XPath可操作的树
    body = etree.HTML(body)

    # 提取影评正文中的所有段落文本：位于class="review-content clearfix"的div下的所有p标签内的文本
    content = body.xpath('//div[@class="review-content clearfix"]//p//text()')
    content = ''.join(content)                               # 将所有段落文本拼接成一个字符串

    # 使用正则表达式将连续的空白字符（包括换行、空格等）替换为空
    info['review'] = re.sub(r'\s+', '', content)

    infos.append(info)                                        # 将处理好的影评信息加入列表

# 将结果写入CSV文件
with open('douban_review.csv', 'w', encoding='utf-8') as f:
    f.write('title,review\n')                                 # 写入表头
    for info in infos:
        f.write(f'{info["title"]} {info["review"]}\n')
    



    


