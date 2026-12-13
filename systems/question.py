"""Pembacaan, validasi, pengacakan, dan pencatatan soal dari data/questions.json."""

import json
import os
import random


class QuestionDataError(Exception):
    """Exception ketika file questions.json tidak ditemukan atau tidak valid."""


class QuestionManager:
    """Memuat, memvalidasi, dan melacak progres pertanyaan untuk satu sesi level."""

    def __init__(self, questions_file):
        self.questions_file = questions_file
        self.all_questions = self._load_and_validate_all()
        self.questions = []
        self.current_index = 0
        self.answer_history = []

    def _load_and_validate_all(self):
        if not os.path.isfile(self.questions_file):
            raise QuestionDataError(f"File soal tidak ditemukan: {self.questions_file}")
        try:
            with open(self.questions_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as err:
            raise QuestionDataError(f"Format JSON pada {self.questions_file} tidak valid: {err}") from err
        except OSError as err:
            raise QuestionDataError(f"Gagal membaca file {self.questions_file}: {err}") from err

        if not isinstance(data, dict):
            raise QuestionDataError("Root questions.json harus berupa objek JSON.")

        for level_key, min_count in (("level_1", 5), ("level_2", 10), ("level_3", 15)):
            items = data.get(level_key)
            if not isinstance(items, list):
                raise QuestionDataError(f"Bagian '{level_key}' harus berupa list di questions.json.")
            if len(items) < min_count:
                raise QuestionDataError(
                    f"'{level_key}' harus memiliki minimal {min_count} soal, saat ini hanya {len(items)} soal."
                )
            for idx, item in enumerate(items, start=1):
                self._validate_question_item(level_key, idx, item)
        return data

    def _validate_question_item(self, level_key, index, item):
        if not isinstance(item, dict):
            raise QuestionDataError(f"Soal ke-{index} pada {level_key} harus berupa objek JSON.")
        for field in ("id", "question", "options", "answer", "explanation"):
            if field not in item:
                raise QuestionDataError(f"Soal ke-{index} pada {level_key} tidak memiliki field '{field}'.")
        options = item["options"]
        if not isinstance(options, list) or len(options) != 4:
            raise QuestionDataError(f"Soal id={item['id']} pada {level_key} harus memiliki tepat 4 pilihan jawaban.")
        if item["answer"] not in options:
            raise QuestionDataError(f"Kunci jawaban soal id={item['id']} pada {level_key} tidak ada di dalam options.")

    def start_level(self, level_number, question_count, shuffle=True, shuffle_options=False):
        """Menyiapkan daftar pertanyaan untuk level yang dipilih (acak jika shuffle=True)."""
        level_key = f"level_{level_number}"
        if level_key not in self.all_questions:
            raise QuestionDataError(f"Soal untuk '{level_key}' tidak tersedia.")

        pool = list(self.all_questions[level_key])
        if len(pool) < question_count:
            raise QuestionDataError(
                f"Jumlah soal di '{level_key}' ({len(pool)}) kurang dari konfigurasi level ({question_count})."
            )
        if shuffle:
            random.shuffle(pool)

        self.questions = []
        for raw in pool[:question_count]:
            item = {**raw, "options": list(raw["options"])}
            if shuffle_options:
                random.shuffle(item["options"])
            self.questions.append(item)
        self.current_index = 0
        self.answer_history = []

    def get_current_question(self):
        return self.questions[self.current_index] if self.current_index < len(self.questions) else None

    def submit_answer(self, selected_option, timed_out=False):
        """Mencatat jawaban pemain dan berpindah ke soal berikutnya."""
        question = self.get_current_question()
        if question is None:
            return None
        correct_answer = question["answer"]
        is_correct = (not timed_out) and (selected_option == correct_answer)
        record = {
            "number": self.current_index + 1,
            "id": question["id"],
            "question": question["question"],
            "options": question["options"],
            "selected_answer": "(Waktu Habis)" if timed_out else selected_option,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question["explanation"],
        }
        self.answer_history.append(record)
        self.current_index += 1
        return record

    def has_more_questions(self):
        return self.current_index < len(self.questions)

    def total_questions(self):
        return len(self.questions)

    def get_counts(self):
        correct = sum(1 for item in self.answer_history if item["is_correct"])
        return correct, len(self.answer_history) - correct
