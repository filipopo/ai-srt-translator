from os import getenv
from json import dumps
from collections import defaultdict
from argparse import ArgumentParser
from pydantic import BaseModel
from openai import AzureOpenAI
from googletrans import Translator
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse, StreamingResponse


default_input_language = 'Autodetect'
default_output_language = 'English'
batch_size = 5


class Line(BaseModel):
    index: int
    text: str


class LineWithTime(Line):
    time: str


class Response(BaseModel):
    items: list[Line]


client = AzureOpenAI(
    api_version='2024-10-21',
    azure_endpoint=getenv('AZURE_OPENAI_ENDPOINT'),
    api_key=getenv('AZURE_OPENAI_KEY')
)

app = FastAPI()


def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]


def parse_srt(path: str) -> list[LineWithTime]:
    entries = defaultdict(list)
    time = {}

    with open(path) as file:
        index = 1
        for line in file:
            line = line.strip()

            if line.isdigit():
                index = int(line)
            elif ' --> ' in line:
                time[index] = line
            elif len(line):
                entries[index].append(line)

    return [
        {'index': index, 'time': time[index], 'text': '\n'.join(text)}
        for index, text in entries.items()
    ]


def write_srt(path: str, lines: list[LineWithTime]):
    with open(path, 'w') as f:
        for line in lines:
            f.write(f'{line['index']}\n')
            f.write(f'{line['time']}\n')
            f.write(f'{line['text']}\n\n')


def translate_srt(input: str, input_language: str = default_input_language, output_language: str = default_output_language):
    lines = parse_srt(input)
    translated = []

    for batch in chunks(lines, batch_size):
        system = (
            'You are a professional translator. '
            f'Translate {batch_size} subtitles in order from {input_language} to {output_language}. '
            'Respond with a JSON object with a "lines" key whose value is a list of objects '
            'with the keys: index and translated text as "text"'
        )

        user = {k: v for k, v in batch.items() if k != 'time'}
        user = dumps(user, ensure_ascii=False)

        print(user)

        #try:
        #    response = client.beta.chat.completions.parse(
        #        model='gpt-4o-mini',
        #        messages=[
        #            {'role': 'system', 'content': system},
        #            {'role': 'user', 'content': user}
        #        ],
        #        response_format=Response,
        #    )

        #    res = response.choices[0].message.parsed
        #except Exception:
        #    translator = Translator()

        #for i in range(len(batch)):
        #    batch[i]['text'] = res.items[i].text

        translated.extend(batch)

    print(f'Translation complete')
    return translated


@app.get('/')
def index():
    return FileResponse('index.html')


@app.post('/')
def upload_file(file: UploadFile):
    try:
        output = translate_srt(file.file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    filename = file.filename or 'translated.srt'

    return StreamingResponse(
        output,
        media_type='text/srt',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


if __name__ == '__main__':
    parser = ArgumentParser(description='Batch translation of SRT files using OpenAI.')
    parser.add_argument('input_file', help='Path to the input srt file')
    parser.add_argument('input_language', default=default_input_language, help='Language the file')
    parser.add_argument('output_language', default=default_output_language, help='Language you want to translate to')

    args = parser.parse_args()
    translated = translate_srt(args.input_file, args.input_language, args.output_language)
    output = f'{args.input_file}-{args.output_language}'

    write_srt(output, translated)
