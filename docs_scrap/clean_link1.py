import re
import json

with open('jmeter_docs.json','r',encoding='utf-8') as file:
    txt  =json.load(file)

for raw in txt:
    title=raw.get("title",'').strip()
    url=raw.get("url",'').strip()
    content=raw.get('content','')
    content = re.sub(r'\n+', ' ', content)  
    content = re.sub(r'[\u200b\u200e\u200f]', '', content)  
    content = re.sub(r'¶', '.', content)  
    content = re.sub(r'\s+', ' ', content).strip()  
    raw['content']=content

with open('cleaned_jmeter.json','w',encoding='utf-8') as file:
    json.dump(txt, file, indent=4, ensure_ascii=False)




