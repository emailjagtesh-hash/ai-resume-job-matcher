from config import client
from schemas.resume import Resume
import json
def extract_resume(text:str)->Resume:

 schema=Resume.model_json_schema()
 response_format={
    "type":"json_object"
 }
 system_prompt=f"""
 Extract the information from Candidate's Resume strictly based on schema and give json output
 Only consider information explicitly stated in resume dont assume related skills.{schema}
 """
 message_system={
    "role":"system",
    "content":system_prompt
 }
 model="openai/gpt-oss-120b"
 role="user"
 prompt=f"""
 This is the resume uploaded by candidate. Thoroughly scan it and extract information{text}
 """
 message={
    "role":role,
    "content":prompt
 }
 messages=[message_system,message]
 response=client.chat.completions.create(model=model,messages=messages,response_format=response_format,temperature=0)
 answer=response.choices[0].message.content
##print(answer)
 raw_json=answer
 data_file=json.loads(raw_json)
 resume=Resume(**data_file)
 return resume
