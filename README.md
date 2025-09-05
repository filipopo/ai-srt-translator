# ai-srt-translator

FastAPI service for translating the language of a subtitle from one language to the other using OpenAI API, with the text being sent in batches and a fallback to Google translate

## API

The application provides a REST API that the website uses internally

<details>
 <summary>/ - POST</summary>

  Translates the given srt file

  Request:

  `curl -F "file=@subtitle.srt" http://127.0.0.1:8000`

  Response:

  ```
  ...
  ```
</details>

## Setup instructions

Open a terminal in this folder and follow these steps

<details>
  <summary>Docker</summary>

  For this approach you will need Docker: https://www.docker.com

  ### Build the image

  `docker build -t srt:latest .`

  If you're building for the cloud, make sure you build for the right platform e.g `--platform linux/amd64`

  ### Run the container

  `docker run --restart unless-stopped -p 8000:8000 srt:latest`

</details>

<details>
  <summary>Manual installation</summary>

  For this approach you will need Python (and pip): https://www.python.org/

  ### Create virtual environment

  `python -m venv venv`

  ### Activate virtual environment

  Windows: `venv\Scripts\activate`

  Linux: `source venv/bin/activate`

  ### Install script dependencies

  `pip install -r requirements.txt`

  ### Run the web app

  `fastapi run srt.py --port 8000`

  After you stop the web app, deactivate the virtual environment by running `deactivate`
</details>

## Notes

After running the web app, you can visit the website at http://127.0.0.1:8000
