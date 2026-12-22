from config import client
from schemas.job_description import JobDescription
import json
def extract_job_description(text:str)->JobDescription:
    schema=JobDescription.model_json_schema()
    response_format={
        "type":"json_object"
    }
    system_Prompt=f"""
    Extract the information from the job description provided by HR.
    Please dont assume the related skills for Job Description.
    Please extract the description carefully keeping preferred and mandatory fields.
    Extract the information strictly on the JSON format
    {schema}
    """
    message_system={
        "role":"system",
        "content":system_Prompt
    }
    model="openai/gpt-oss-120b"
    role="user"
    prompt=f"""
    This is the job requirement uploaded by the HR.
    Extract all relevant information according to the schema,
    including job title, required skills, required experience,
    required education, and required responsibilities and also extract
    preferred skills, education and experience.
    Job Description:
    {text}
    """
    message={
        "role":role,
        "content":prompt
    }
    messages=[message_system, message]
    response=client.chat.completions.create(model=model,messages=messages,response_format=response_format,temperature=0)
    answer=response.choices[0].message.content
    raw_json=answer
    job_file=json.loads(raw_json)
    job=JobDescription(**job_file)
    return job

