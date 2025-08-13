import re
import json 

with open ('Gateway_v2.json','r') as file:
    data=json.load(file)

for raw in data:
    content = raw.get('content', '')
    content = re.sub(r'[^\x00-\x7F]+', ' ', content)  
    content = re.sub(r'\s+', ' ', content).strip() 
    raw['content'] = content  

with open('cleaned_gatewayv2.json', 'w', encoding='utf-8') as file:
    json.dump(data, file, indent=2, ensure_ascii=False)

    
