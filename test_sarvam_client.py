import base64
import io
import json
import unittest
import zipfile
from unittest.mock import Mock

import requests

from sarvam_client import SarvamAPIError, SarvamClient


class SarvamClientTests(unittest.TestCase):
    def setUp(self):
        self.session = Mock(spec=requests.Session)
        self.client = SarvamClient("test-key", session=self.session)

    def test_recap_uses_v1_endpoint_and_validates_three_questions(self):
        payload = {
            "audio_recap": "A short recap.",
            "memory_hook": "An idea is a seed.",
            "recall_questions": [
                {"q": "Q1", "answer": "A1"},
                {"q": "Q2", "answer": "A2"},
                {"q": "Q3", "answer": "A3"},
            ],
        }
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "choices": [{"message": {"content": json.dumps(payload)}}]
        }
        self.session.request.return_value = response

        result = self.client.create_recap("A passage.", "English")

        self.assertEqual(result, payload)
        args, kwargs = self.session.request.call_args
        self.assertEqual(args[:2], ("POST", "https://api.sarvam.ai/v1/chat/completions"))
        self.assertEqual(kwargs["headers"]["api-subscription-key"], "test-key")

    def test_recap_rejects_wrong_question_count(self):
        response = Mock()
        response.ok = True
        response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "audio_recap": "A recap.",
                                "memory_hook": "A hook.",
                                "recall_questions": [],
                            }
                        )
                    }
                }
            ]
        }
        self.session.request.return_value = response

        with self.assertRaises(SarvamAPIError):
            self.client.create_recap("A passage.", "English")

    def test_text_to_speech_decodes_returned_audio(self):
        audio = b"audio bytes"
        response = Mock()
        response.ok = True
        response.json.return_value = {"audios": [base64.b64encode(audio).decode()]}
        self.session.request.return_value = response

        self.assertEqual(self.client.text_to_speech("A recap.", "en-IN"), audio)
        request_data = self.session.request.call_args.kwargs["json"]
        self.assertEqual(request_data["model"], "bulbul:v3")
        self.assertEqual(request_data["language_code"], "en-IN")

    def test_document_extraction_polls_and_downloads_markdown_without_forwarding_key(self):
        archive_buffer = io.BytesIO()
        with zipfile.ZipFile(archive_buffer, "w") as archive:
            archive.writestr("page.md", "# A page\n\nReadable text.")

        responses = []
        for payload in (
            {"job_id": "job-123", "status": "pending"},
            {"status": "completed"},
            {"url": "https://download.example/signed"},
        ):
            response = Mock()
            response.ok = True
            response.json.return_value = payload
            responses.append(response)
        archive_response = Mock()
        archive_response.ok = True
        archive_response.content = archive_buffer.getvalue()
        responses.append(archive_response)
        self.session.request.side_effect = responses

        result = self.client.extract_document_text("page.pdf", b"pdf", "en-IN")

        self.assertEqual(result, "# A page\n\nReadable text.")
        calls = self.session.request.call_args_list
        self.assertEqual(
            calls[0].kwargs["data"],
            {"language": "en-IN", "output_format": "md"},
        )
        self.assertEqual(calls[0].kwargs["headers"]["api-subscription-key"], "test-key")
        self.assertEqual(calls[3].kwargs["headers"], {})

    def test_transcription_uses_saaras_v4(self):
        response = Mock()
        response.ok = True
        response.json.return_value = {"transcript": "I remember the main idea."}
        self.session.request.return_value = response

        transcript = self.client.transcribe_audio("recall.wav", b"audio", "en-IN")

        self.assertEqual(transcript, "I remember the main idea.")
        request_data = self.session.request.call_args.kwargs["data"]
        self.assertEqual(request_data["model"], "saaras:v4")
        self.assertEqual(request_data["language_code"], "en-IN")

    def test_http_error_is_reported(self):
        response = Mock()
        response.ok = False
        response.status_code = 403
        response.json.return_value = {"message": "Invalid API key"}
        self.session.request.return_value = response

        with self.assertRaisesRegex(SarvamAPIError, "HTTP 403"):
            self.client.create_recap("A passage.", "English")


if __name__ == "__main__":
    unittest.main()
