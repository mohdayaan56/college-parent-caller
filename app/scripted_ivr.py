"""Record-grounded, keypad-only faculty announcements. No STT or LLM calls."""
from dataclasses import dataclass
from datetime import date

from app.config import settings
from app.conversation import CallSession, CallState, TurnResult
from app.csv_store import CsvError, find_by_phone
from app.language import phrase, subject_label

LANGUAGE_KEYS = {'1': 'en', '2': 'kn', '3': 'hi'}
LANGUAGE_INSTRUCTIONS = [
    ('Press 1 for English.', 'en'),
    ('ಕನ್ನಡಕ್ಕಾಗಿ 2 ಅನ್ನು ಒತ್ತಿ.', 'kn'),
    ('हिंदी के लिए 3 दबाइए।', 'hi'),
]

TEXT = {
    'en': {
        'identity': 'Are we speaking with the parents of {students}? Press 1 to confirm, or press 2 if this is the wrong number.',
        'menu': 'Press 1 to hear all subject marks. Press 2 for attendance. Press 3 to know the upcoming SAP date.',
        'replay': 'To listen to this message once again, press 1. To exit, press 2. To return to the main menu, press 3.',
        'marks': '{student}. The marks in all subjects are: {marks}. The total is {total} out of {maximum}, which is {percentage} percent.',
        'attendance': '{student} has {attendance} percent attendance.',
        'sap': 'The upcoming SAP date for {student} is {date}.',
        'time': 'Time: {value}.', 'venue': 'Venue: {value}.',
        'missing_attendance': 'Attendance has not been uploaded for {student}. Please contact the mentor.',
        'missing_sap': 'An upcoming SAP date has not been uploaded for {student}. Please contact the mentor.',
        'mentor': 'For other details about {student}, please contact mentor {name}, on {phone}.',
        'missing_mentor': 'For other details about {student}, please contact the college office. Mentor contact details have not been uploaded.',
        'bye': 'Thank you. Goodbye.',
        'wrong': 'Sorry for the inconvenience. No student details will be shared. Goodbye.',
        'unavailable': 'The student records are unavailable. Please contact the college office. Goodbye.',
        'invalid': 'That option is not available. Please use your phone keypad.',
        'timeout': 'No keypad response was received. Please use your phone keypad.',
    },
    'kn': {
        'identity': 'ನಾವು {students} ಅವರ ಪೋಷಕರೊಂದಿಗೆ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆಯೇ? ದೃಢೀಕರಿಸಲು 1 ಒತ್ತಿ. ಇದು ತಪ್ಪು ಸಂಖ್ಯೆಯಾಗಿದ್ದರೆ 2 ಒತ್ತಿ.',
        'menu': 'ಎಲ್ಲಾ ವಿಷಯಗಳ ಅಂಕಗಳನ್ನು ಕೇಳಲು 1 ಒತ್ತಿ. ಹಾಜರಾತಿಗಾಗಿ 2 ಒತ್ತಿ. ಮುಂಬರುವ ಎಸ್ ಎ ಪಿ ದಿನಾಂಕ ತಿಳಿಯಲು 3 ಒತ್ತಿ.',
        'replay': 'ಈ ಸಂದೇಶವನ್ನು ಮತ್ತೊಮ್ಮೆ ಕೇಳಲು 1 ಒತ್ತಿ. ನಿರ್ಗಮಿಸಲು 2 ಒತ್ತಿ. ಮುಖ್ಯ ಮೆನುಗೆ ಹಿಂತಿರುಗಲು 3 ಒತ್ತಿ.',
        'marks': '{student} ಅವರ ಎಲ್ಲಾ ವಿಷಯಗಳ ಅಂಕಗಳು: {marks}. ಒಟ್ಟು {maximum}ರಲ್ಲಿ {total} ಅಂಕಗಳು. ಶೇಕಡಾವಾರು {percentage}.',
        'attendance': '{student} ಅವರ ಹಾಜರಾತಿ ಶೇಕಡಾ {attendance}.',
        'sap': '{student} ಅವರ ಮುಂಬರುವ ಎಸ್ ಎ ಪಿ ದಿನಾಂಕ {date}.',
        'time': 'ಸಮಯ: {value}.', 'venue': 'ಸ್ಥಳ: {value}.',
        'missing_attendance': '{student} ಅವರ ಹಾಜರಾತಿಯನ್ನು ಅಪ್ಲೋಡ್ ಮಾಡಲಾಗಿಲ್ಲ. ದಯವಿಟ್ಟು ಮಾರ್ಗದರ್ಶಕರನ್ನು ಸಂಪರ್ಕಿಸಿ.',
        'missing_sap': '{student} ಅವರ ಮುಂಬರುವ ಎಸ್ ಎ ಪಿ ದಿನಾಂಕವನ್ನು ಅಪ್ಲೋಡ್ ಮಾಡಲಾಗಿಲ್ಲ. ದಯವಿಟ್ಟು ಮಾರ್ಗದರ್ಶಕರನ್ನು ಸಂಪರ್ಕಿಸಿ.',
        'mentor': '{student} ಅವರ ಇತರ ವಿವರಗಳಿಗಾಗಿ ಮಾರ್ಗದರ್ಶಕರಾದ {name} ಅವರನ್ನು {phone} ಸಂಖ್ಯೆಯಲ್ಲಿ ಸಂಪರ್ಕಿಸಿ.',
        'missing_mentor': '{student} ಅವರ ಇತರ ವಿವರಗಳಿಗಾಗಿ ಕಾಲೇಜು ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. ಮಾರ್ಗದರ್ಶಕರ ಸಂಪರ್ಕ ವಿವರಗಳನ್ನು ಅಪ್ಲೋಡ್ ಮಾಡಲಾಗಿಲ್ಲ.',
        'bye': 'ಧನ್ಯವಾದಗಳು. ನಮಸ್ಕಾರ.',
        'wrong': 'ಅನಾನುಕೂಲತೆಗಾಗಿ ಕ್ಷಮಿಸಿ. ವಿದ್ಯಾರ್ಥಿಯ ವಿವರಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳಲಾಗುವುದಿಲ್ಲ. ನಮಸ್ಕಾರ.',
        'unavailable': 'ವಿದ್ಯಾರ್ಥಿಯ ದಾಖಲೆಗಳು ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಕಾಲೇಜು ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. ನಮಸ್ಕಾರ.',
        'invalid': 'ಈ ಆಯ್ಕೆ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಫೋನಿನ ಕೀಪ್ಯಾಡ್ ಬಳಸಿ.',
        'timeout': 'ಕೀಪ್ಯಾಡ್ ಪ್ರತಿಕ್ರಿಯೆ ಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಫೋನಿನ ಕೀಪ್ಯಾಡ್ ಬಳಸಿ.',
    },
    'hi': {
        'identity': 'क्या हम {students} के माता-पिता से बात कर रहे हैं? पुष्टि करने के लिए 1 दबाइए। यदि यह गलत नंबर है, तो 2 दबाइए।',
        'menu': 'सभी विषयों के अंक सुनने के लिए 1 दबाइए। उपस्थिति के लिए 2 दबाइए। आगामी एस ए पी की तारीख जानने के लिए 3 दबाइए।',
        'replay': 'यह संदेश दोबारा सुनने के लिए 1 दबाइए। कॉल समाप्त करने के लिए 2 दबाइए। मुख्य मेनू पर लौटने के लिए 3 दबाइए।',
        'marks': '{student} के सभी विषयों के अंक हैं: {marks}। कुल {maximum} में से {total} अंक, यानी {percentage} प्रतिशत।',
        'attendance': '{student} की उपस्थिति {attendance} प्रतिशत है।',
        'sap': '{student} के आगामी एस ए पी की तारीख {date} है।',
        'time': 'समय: {value}।', 'venue': 'स्थान: {value}।',
        'missing_attendance': '{student} की उपस्थिति अपलोड नहीं की गई है। कृपया मेंटर से संपर्क करें।',
        'missing_sap': '{student} की आगामी एस ए पी की तारीख अपलोड नहीं की गई है। कृपया मेंटर से संपर्क करें।',
        'mentor': '{student} के बारे में अन्य जानकारी के लिए मेंटर {name} से {phone} पर संपर्क करें।',
        'missing_mentor': '{student} के बारे में अन्य जानकारी के लिए कॉलेज कार्यालय से संपर्क करें। मेंटर का संपर्क विवरण अपलोड नहीं किया गया है।',
        'bye': 'धन्यवाद। नमस्ते।',
        'wrong': 'असुविधा के लिए क्षमा करें। छात्र की जानकारी साझा नहीं की जाएगी। नमस्ते।',
        'unavailable': 'छात्र के रिकॉर्ड उपलब्ध नहीं हैं। कृपया कॉलेज कार्यालय से संपर्क करें। नमस्ते।',
        'invalid': 'यह विकल्प उपलब्ध नहीं है। कृपया अपने फोन के कीपैड का उपयोग करें।',
        'timeout': 'कीपैड से कोई जवाब नहीं मिला। कृपया अपने फोन के कीपैड का उपयोग करें।',
    },
}

MONTHS = {
    'en': 'January February March April May June July August September October November December'.split(),
    'hi': 'जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर'.split(),
    'kn': 'ಜನವರಿ ಫೆಬ್ರವರಿ ಮಾರ್ಚ್ ಏಪ್ರಿಲ್ ಮೇ ಜೂನ್ ಜುಲೈ ಆಗಸ್ಟ್ ಸೆಪ್ಟೆಂಬರ್ ಅಕ್ಟೋಬರ್ ನವೆಂಬರ್ ಡಿಸೆಂಬರ್'.split(),
}


def opening_segments():
    return [(f'Hello. We are calling from {settings.college_name}.', 'en'), *LANGUAGE_INSTRUCTIONS]


def language_menu():
    return ' '.join(text for text, _ in opening_segments())


@dataclass
class ScriptedCallSession(CallSession):
    scripted: bool = True
    invalid_attempts: int = 0
    selected_option: str = ''

    def text(self, key, **values):
        return TEXT.get(self.language, TEXT['en'])[key].format(**values)

    def student_label(self, row):
        return getattr(row, f'student_name_{self.language}', '') or row.student_name

    def result(self, reply, *, hangup=False):
        return TurnResult(self.session_id, self.state, reply, hangup=hangup, verified=self.was_verified)

    def greeting(self):
        try:
            self.wards = list(self.records) if self.records is not None else find_by_phone(self.expected_phone)
            # A shared number with conflicting parent names cannot authorize disclosure.
            if not self.wards or len({row.parent_name.strip().casefold() for row in self.wards}) != 1:
                raise CsvError('No unambiguous parent record')
        except CsvError as exc:
            self.csv_ok, self.csv_error = False, str(exc)
            self.state = CallState.ENDED
            return self.result(self.text('unavailable'), hangup=True)
        self.was_verified = False
        self.invalid_attempts = 0
        self.language = 'en'
        self.state = CallState.AWAITING_LANGUAGE
        return self.result(language_menu())

    def prompt(self):
        if self.state == CallState.AWAITING_LANGUAGE:
            return language_menu()
        if self.state == CallState.AWAITING_NAME:
            return self.text('identity', students=', '.join(self.student_label(row) for row in self.wards))
        if self.state == CallState.AWAITING_OPTION:
            return self.text('menu')
        return self.text('replay')

    def mentor_message(self):
        return ' '.join(self.text('mentor', student=self.student_label(row),
                                 name=(getattr(row, f'mentor_name_{self.language}', '')
                                       or row.mentor_name or row.teacher_name),
                                 phone=row.mentor_phone or row.teacher_phone)
                        if (row.mentor_name or row.teacher_name) and (row.mentor_phone or row.teacher_phone)
                        else self.text('missing_mentor', student=self.student_label(row))
                        for row in self.wards)

    def finish(self):
        self.state = CallState.ENDED
        message = self.mentor_message() + ' ' if self.was_verified else ''
        return self.result(message + self.text('bye'), hangup=True)

    def announcement(self, option):
        messages = []
        for row in self.wards:
            student = self.student_label(row)
            if option == '1':
                marks = ', '.join(phrase(self.language, 'mark', subject=subject_label(self.language, subject),
                                        score=score, maximum=settings.max_marks_per_subject)
                                  for subject, score in row.marks.items())
                message = self.text('marks', student=student, marks=marks, total=row.total,
                                    maximum=row.max_total, percentage=row.percentage)
            elif option == '2':
                message = (self.text('attendance', student=student, attendance=f'{row.attendance_percentage:g}')
                           if row.attendance_percentage is not None else self.text('missing_attendance', student=student))
            else:
                sap = date.fromisoformat(row.sap_date) if row.sap_date else None
                if sap and sap >= date.today():
                    spoken_date = f'{sap.day} {MONTHS[self.language][sap.month - 1]} {sap.year}'
                    message = self.text('sap', student=student, date=spoken_date)
                    for key, value in (('time', row.sap_time), ('venue', row.sap_venue)):
                        if value:
                            value = getattr(row, f'sap_{key}_{self.language}', '') or value
                            message += ' ' + self.text(key, value=value)
                else:
                    message = self.text('missing_sap', student=student)
            messages.append(message)
        return ' '.join(messages)

    def handle_text(self, utterance, use_llm=None):
        # This method accepts a keypad event only. Spoken text is never interpreted.
        self.last_llm_used, self.last_llm_seconds, self.last_requests = False, 0.0, []
        if self.state in {CallState.ENDED, CallState.DENIED}:
            return self.result(self.text('bye'), hangup=True)
        key = str(utterance or '').strip()
        allowed = {'1', '2', '3'} if self.state in {CallState.AWAITING_LANGUAGE, CallState.AWAITING_OPTION, CallState.AWAITING_REPLAY} else {'1', '2'}
        if key not in allowed:
            self.invalid_attempts += 1
            if self.invalid_attempts >= 3:
                return self.finish()
            prefix = self.text('invalid' if key else 'timeout')
            return self.result(prefix + ' ' + self.prompt())
        self.invalid_attempts = 0
        if self.state == CallState.AWAITING_LANGUAGE:
            self.language = LANGUAGE_KEYS[key]
            self.state = CallState.AWAITING_NAME
            return self.result(self.prompt())
        if self.state == CallState.AWAITING_NAME:
            if key == '2':
                self.state = CallState.DENIED
                return self.result(self.text('wrong'), hangup=True)
            self.was_verified = True
            self.active_student_id = self.wards[0].student_id
            self.state = CallState.AWAITING_OPTION
            return self.result(self.prompt())
        if self.state == CallState.AWAITING_OPTION:
            self.selected_option = key
            self.last_answer_reply = self.announcement(key)
            self.state = CallState.AWAITING_REPLAY
            return self.result(self.last_answer_reply + ' ' + self.prompt())
        if key == '1':
            return self.result(self.last_answer_reply + ' ' + self.prompt())
        if key == '3':
            self.state = CallState.AWAITING_OPTION
            return self.result(self.prompt())
        return self.finish()


def audio_plan(session, languages=None):
    """Enumerate scripted prompts for optional offline checks."""
    from copy import deepcopy
    opening = deepcopy(session)
    greeting = opening.greeting()
    plan = [(greeting.reply, opening.language)]
    if greeting.hangup:
        return plan
    for key in ('invalid', 'timeout'):
        plan.append((opening.text(key) + ' ' + language_menu(), 'en'))
    for language in tuple(languages or ('en', 'kn', 'hi')):
        if language not in TEXT:
            raise ValueError('Unsupported preparation language')
        clone = deepcopy(opening)
        clone.language = language
        for state in (CallState.AWAITING_NAME, CallState.AWAITING_OPTION, CallState.AWAITING_REPLAY):
            clone.state = state
            plan.append((clone.prompt(), language))
            for key in ('invalid', 'timeout'):
                plan.append((clone.text(key) + ' ' + clone.prompt(), language))
        clone.was_verified = True
        for option in ('1', '2', '3'):
            plan.append((clone.announcement(option) + ' ' + clone.text('replay'), language))
        for key in ('wrong', 'bye', 'unavailable'):
            plan.append((clone.text(key), language))
        plan.append((clone.mentor_message() + ' ' + clone.text('bye'), language))
    return list(dict.fromkeys(plan))
