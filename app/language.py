"""Fixed call scripts. Have a native speaker review Hindi and Kannada before rollout."""

TEXT = {
    "en": {
        "choose_language": "Hello, this is an automated call from {college}. Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "language_retry": "Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "confirm_parent": "Can you confirm your identity? Am I speaking with {parent}?",
        "confirm_retry": "I could not confirm your identity. Am I speaking with {parent}? You can also tell me your full name.",
        "greeting": "Hello, this is an automated marks call from {college}. May I know your full name?",
        "opt_out": "Understood. We will stop calling this number. Goodbye.",
        "deny": "I'm sorry, I could not verify your identity. For privacy reasons I cannot share any student information. Goodbye.",
        "csv_fail": "I'm sorry, the student records are unavailable right now. I cannot share any marks. Please try again later. Goodbye.",
        "stt_fail": "I could not hear that clearly. Please say that again.",
        "intro": "Thank you, {parent}. I'm calling to inform you about the marks of your ward, {student}.",
        "ask_question": "What would you like to know about {student}?",
        "marks": "{student} scored {subjects}. The total is {total} out of {max_total}, which is {percentage} percent.",
        "mark": "{subject} {score} out of {maximum}",
        "all_subjects": "{student}'s subject marks are: {subjects}.",
        "subject": "{student} scored {score} out of {maximum} in {subject}.",
        "percentage": "{student}'s overall percentage is {percentage} percent.",
        "total": "{student}'s total is {total} out of {max_total}.",
        "performance": "Based on the recorded marks, {student} scored {total} out of {max_total}, or {percentage} percent. I do not have attendance or teacher feedback.",
        "performance_core": "Based on the recorded marks, {student} scored {total} out of {max_total}, or {percentage} percent.",
        "performance_limit": "I do not have attendance or teacher feedback.",
        "lowest_subject": "{student}'s lowest recorded mark is {score} out of {maximum} in {subjects}. A teacher can assess where improvement is needed.",
        "class": "{student} is in class {class_name} section {section}.",
        "clarify": "I can share subject marks, the total, or the percentage. What would you like to know?",
        "which_subject": "I can share marks for {subjects}. Which subject would you like?",
        "contact": "For other questions, please contact {teacher} at {phone}.",
        "no_contact": "I do not have the teacher's contact details. You can contact the college office. Is there another question about the recorded marks?",
        "data_unavailable": "I do not have that information in the student records. Is there another question about the recorded marks I can help with?",
        "out_of_scope": "I cannot do that during this call. Is there another question about the recorded marks?",
        "other_student": "I can share details only for students linked to this verified parent.",
        "name_retry": "I could not match that name with this phone number. Please say your full name.",
        "multiple": "I have marks for {students}. I will start with {student}.",
        "bye": "Thank you for your time, {parent}. Goodbye.",
        "anything_else": "Do you have any other questions, or shall we end the call?",
    },
    "hi": {
        "choose_language": "Hello, this is an automated call from {college}. Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "language_retry": "Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "confirm_parent": "कृपया अपनी पहचान की पुष्टि करें। क्या मेरी बात {parent} से हो रही है?",
        "confirm_retry": "मैं आपकी पहचान की पुष्टि नहीं कर पाया। क्या मेरी बात {parent} से हो रही है? आप अपना पूरा नाम भी बता सकते हैं।",
        "greeting": "नमस्ते। यह {college} से अंकों के बारे में स्वचालित कॉल है। कृपया अपना पूरा नाम बताइए।",
        "opt_out": "ठीक है। हम इस नंबर पर दोबारा कॉल नहीं करेंगे। धन्यवाद।",
        "deny": "माफ़ कीजिए, आपकी पहचान की पुष्टि नहीं हो सकी। गोपनीयता के लिए मैं छात्र की जानकारी साझा नहीं कर सकता। धन्यवाद।",
        "csv_fail": "माफ़ कीजिए, छात्र के रिकॉर्ड अभी उपलब्ध नहीं हैं। कृपया बाद में प्रयास करें। धन्यवाद।",
        "stt_fail": "मैं ठीक से सुन नहीं पाया। कृपया दोबारा कहिए।",
        "intro": "धन्यवाद, {parent}। मैं आपके बच्चे {student} के अंकों की जानकारी दे रहा हूँ।",
        "ask_question": "आप {student} के बारे में क्या जानना चाहेंगे?",
        "marks": "{student} के अंक हैं: {subjects}। कुल {max_total} में से {total}, यानी {percentage} प्रतिशत।",
        "mark": "{subject} में {maximum} में से {score}",
        "all_subjects": "{student} के सभी विषयों के अंक हैं: {subjects}।",
        "subject": "{student} को {subject} में {maximum} में से {score} अंक मिले।",
        "percentage": "{student} का कुल प्रतिशत {percentage} है।",
        "total": "{student} को कुल {max_total} में से {total} अंक मिले।",
        "performance": "उपलब्ध अंकों के अनुसार, {student} को {max_total} में से {total} अंक मिले, यानी {percentage} प्रतिशत। मेरे पास उपस्थिति या शिक्षकों की टिप्पणियाँ नहीं हैं।",
        "performance_core": "उपलब्ध अंकों के अनुसार, {student} को {max_total} में से {total} अंक मिले, यानी {percentage} प्रतिशत।",
        "performance_limit": "मेरे पास उपस्थिति या शिक्षकों की टिप्पणियाँ नहीं हैं।",
        "lowest_subject": "{student} के दर्ज अंकों में सबसे कम {subjects} में {maximum} में से {score} हैं। कहाँ सुधार की ज़रूरत है, यह शिक्षक बता सकते हैं।",
        "class": "{student} कक्षा {class_name}, सेक्शन {section} में है।",
        "clarify": "मैं विषय के अंक, कुल अंक या प्रतिशत बता सकता हूँ। आप क्या जानना चाहेंगे?",
        "which_subject": "मैं {subjects} के अंक बता सकता हूँ। कौन सा विषय चाहिए?",
        "contact": "अन्य सवालों के लिए {teacher} से {phone} पर संपर्क करें।",
        "no_contact": "मेरे पास शिक्षक की संपर्क जानकारी नहीं है। आप कॉलेज कार्यालय से संपर्क कर सकते हैं। क्या आप दर्ज अंकों के बारे में कुछ और पूछना चाहेंगे?",
        "data_unavailable": "छात्र के रिकॉर्ड में यह जानकारी उपलब्ध नहीं है। क्या आप दर्ज अंकों के बारे में कुछ और पूछना चाहेंगे?",
        "out_of_scope": "मैं इस कॉल पर यह काम नहीं कर सकता। क्या आप दर्ज अंकों के बारे में कुछ और पूछना चाहेंगे?",
        "other_student": "मैं केवल इस सत्यापित अभिभावक से जुड़े छात्रों की जानकारी साझा कर सकता हूँ।",
        "name_retry": "यह नाम इस फ़ोन नंबर से मेल नहीं खाता। कृपया अपना पूरा नाम बताइए।",
        "multiple": "मेरे पास {students} के अंक हैं। पहले {student} के अंक बताऊँगा।",
        "bye": "आपके समय के लिए धन्यवाद, {parent}। नमस्ते।",
        "anything_else": "क्या आप कुछ और पूछना चाहेंगे, या हम कॉल समाप्त करें?",
    },
    "kn": {
        "choose_language": "Hello, this is an automated call from {college}. Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "language_retry": "Press 1 for English. हिंदी के लिए 2 दबाइए। ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.",
        "confirm_parent": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಗುರುತನ್ನು ದೃಢಪಡಿಸಿ. ನಾನು {parent} ಅವರೊಂದಿಗೆ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆಯೇ?",
        "confirm_retry": "ನಿಮ್ಮ ಗುರುತನ್ನು ದೃಢಪಡಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ನಾನು {parent} ಅವರೊಂದಿಗೆ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆಯೇ? ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನೂ ಹೇಳಬಹುದು.",
        "greeting": "ನಮಸ್ಕಾರ. ಇದು {college}ದಿಂದ ಅಂಕಗಳ ಕುರಿತು ಸ್ವಯಂಚಾಲಿತ ಕರೆ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನು ಹೇಳಿ.",
        "opt_out": "ಸರಿ. ಈ ಸಂಖ್ಯೆಗೆ ಮತ್ತೆ ಕರೆ ಮಾಡುವುದಿಲ್ಲ. ಧನ್ಯವಾದಗಳು.",
        "deny": "ಕ್ಷಮಿಸಿ, ನಿಮ್ಮ ಗುರುತನ್ನು ದೃಢೀಕರಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಗೌಪ್ಯತೆಯ ಕಾರಣದಿಂದ ವಿದ್ಯಾರ್ಥಿಯ ಮಾಹಿತಿಯನ್ನು ಹಂಚಿಕೊಳ್ಳಲು ಸಾಧ್ಯವಿಲ್ಲ. ಧನ್ಯವಾದಗಳು.",
        "csv_fail": "ಕ್ಷಮಿಸಿ, ವಿದ್ಯಾರ್ಥಿಯ ದಾಖಲೆಗಳು ಈಗ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ನಂತರ ಪ್ರಯತ್ನಿಸಿ. ಧನ್ಯವಾದಗಳು.",
        "stt_fail": "ನನಗೆ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ.",
        "intro": "ಧನ್ಯವಾದಗಳು, {parent}. ನಿಮ್ಮ ಮಗು {student} ಅವರ ಅಂಕಗಳನ್ನು ತಿಳಿಸುತ್ತೇನೆ.",
        "ask_question": "{student} ಅವರ ಬಗ್ಗೆ ನೀವು ಏನು ತಿಳಿಯಲು ಬಯಸುತ್ತೀರಿ?",
        "marks": "{student} ಅವರ ಅಂಕಗಳು: {subjects}. ಒಟ್ಟು {max_total}ರಲ್ಲಿ {total}, ಅಂದರೆ {percentage} ಶೇಕಡಾ.",
        "mark": "{subject} ವಿಷಯದಲ್ಲಿ {maximum}ರಲ್ಲಿ {score}",
        "all_subjects": "{student} ಅವರ ಎಲ್ಲಾ ವಿಷಯಗಳ ಅಂಕಗಳು: {subjects}.",
        "subject": "{student} ಅವರು {subject} ವಿಷಯದಲ್ಲಿ {maximum}ರಲ್ಲಿ {score} ಅಂಕಗಳನ್ನು ಪಡೆದಿದ್ದಾರೆ.",
        "percentage": "{student} ಅವರ ಒಟ್ಟು ಶೇಕಡಾವಾರು {percentage}.",
        "total": "{student} ಅವರು ಒಟ್ಟು {max_total}ರಲ್ಲಿ {total} ಅಂಕಗಳನ್ನು ಪಡೆದಿದ್ದಾರೆ.",
        "performance": "ದಾಖಲಾದ ಅಂಕಗಳ ಪ್ರಕಾರ, {student} ಅವರು {max_total}ರಲ್ಲಿ {total} ಅಂಕಗಳನ್ನು ಪಡೆದಿದ್ದಾರೆ, ಅಂದರೆ {percentage} ಶೇಕಡಾ. ಹಾಜರಾತಿ ಅಥವಾ ಶಿಕ್ಷಕರ ಅಭಿಪ್ರಾಯ ನನ್ನ ಬಳಿ ಇಲ್ಲ.",
        "performance_core": "ದಾಖಲಾದ ಅಂಕಗಳ ಪ್ರಕಾರ, {student} ಅವರು {max_total}ರಲ್ಲಿ {total} ಅಂಕಗಳನ್ನು ಪಡೆದಿದ್ದಾರೆ, ಅಂದರೆ {percentage} ಶೇಕಡಾ.",
        "performance_limit": "ಹಾಜರಾತಿ ಅಥವಾ ಶಿಕ್ಷಕರ ಅಭಿಪ್ರಾಯ ನನ್ನ ಬಳಿ ಇಲ್ಲ.",
        "lowest_subject": "{student} ಅವರ ದಾಖಲಾದ ಅಂಕಗಳಲ್ಲಿ {subjects} ವಿಷಯದಲ್ಲಿ {maximum}ರಲ್ಲಿ {score} ಅಂಕಗಳು ಅತಿ ಕಡಿಮೆ. ಯಾವ ವಿಷಯದಲ್ಲಿ ಸುಧಾರಣೆ ಬೇಕು ಎಂಬುದನ್ನು ಶಿಕ್ಷಕರು ನಿರ್ಧರಿಸಬಹುದು.",
        "class": "{student} ಅವರು {class_name}ನೇ ತರಗತಿ, {section} ವಿಭಾಗದಲ್ಲಿದ್ದಾರೆ.",
        "clarify": "ನಾನು ವಿಷಯದ ಅಂಕಗಳು, ಒಟ್ಟು ಅಂಕಗಳು ಅಥವಾ ಶೇಕಡಾವಾರು ತಿಳಿಸಬಹುದು. ನಿಮಗೆ ಏನು ಬೇಕು?",
        "which_subject": "ನಾನು {subjects} ವಿಷಯಗಳ ಅಂಕಗಳನ್ನು ತಿಳಿಸಬಹುದು. ಯಾವ ವಿಷಯ ಬೇಕು?",
        "contact": "ಇತರ ಪ್ರಶ್ನೆಗಳಿಗೆ {teacher} ಅವರನ್ನು {phone} ಸಂಖ್ಯೆಯಲ್ಲಿ ಸಂಪರ್ಕಿಸಿ.",
        "no_contact": "ನನ್ನ ಬಳಿ ಶಿಕ್ಷಕರ ಸಂಪರ್ಕ ವಿವರಗಳಿಲ್ಲ. ನೀವು ಕಾಲೇಜು ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಬಹುದು. ದಾಖಲಾದ ಅಂಕಗಳ ಬಗ್ಗೆ ಇನ್ನೇನಾದರೂ ಪ್ರಶ್ನೆ ಇದೆಯೇ?",
        "data_unavailable": "ವಿದ್ಯಾರ್ಥಿಯ ದಾಖಲೆಗಳಲ್ಲಿ ಆ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ. ದಾಖಲಾದ ಅಂಕಗಳ ಬಗ್ಗೆ ಇನ್ನೇನಾದರೂ ಪ್ರಶ್ನೆ ಇದೆಯೇ?",
        "out_of_scope": "ಈ ಕರೆಯಲ್ಲಿ ಅದನ್ನು ಮಾಡಲು ಸಾಧ್ಯವಿಲ್ಲ. ದಾಖಲಾದ ಅಂಕಗಳ ಬಗ್ಗೆ ಇನ್ನೇನಾದರೂ ಪ್ರಶ್ನೆ ಇದೆಯೇ?",
        "other_student": "ಪರಿಶೀಲಿಸಿದ ಈ ಪೋಷಕರಿಗೆ ಸಂಬಂಧಿಸಿದ ವಿದ್ಯಾರ್ಥಿಗಳ ಮಾಹಿತಿಯನ್ನು ಮಾತ್ರ ಹಂಚಿಕೊಳ್ಳಬಹುದು.",
        "name_retry": "ಈ ಹೆಸರು ಈ ಫೋನ್ ಸಂಖ್ಯೆಗೆ ಹೊಂದಿಕೆಯಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನು ಹೇಳಿ.",
        "multiple": "ನನ್ನ ಬಳಿ {students} ಅವರ ಅಂಕಗಳಿವೆ. ಮೊದಲು {student} ಅವರ ಅಂಕಗಳನ್ನು ಹೇಳುತ್ತೇನೆ.",
        "bye": "ನಿಮ್ಮ ಸಮಯಕ್ಕೆ ಧನ್ಯವಾದಗಳು, {parent}. ನಮಸ್ಕಾರ.",
        "anything_else": "ನಿಮಗೆ ಇನ್ನೇನಾದರೂ ಪ್ರಶ್ನೆಗಳಿವೆಯೇ, ಅಥವಾ ಕರೆಯನ್ನು ಮುಗಿಸೋಣವೇ?",
    },
}

QA_TEXT = {
    'en': {
        'understanding_fail': 'I could not understand that reliably. Could you ask the question again?',
        'subset_total': "{student}'s combined marks in {subjects} are {total} out of {maximum}.",
        'subset_percentage': "{student}'s percentage across {subjects} is {value} percent.",
        'average': "{student}'s average across {subjects} is {value} out of {maximum} per subject.",
        'highest_subject': "{student}'s highest recorded mark is {score} out of {maximum} in {subjects}.",
        'compare': '{first}: {a}; {second}: {b}. The difference is {difference} marks.',
        'compare_clarify': 'Which two subjects would you like me to compare?',
        'shortfall': '{student} has {total} marks across {subjects}. To reach {target}, the additional marks needed are {missing}.',
        'invalid_target': 'The maximum for those subjects is {maximum}. What target should I use?',
        'threshold_clarify': 'What mark or percentage threshold should I use?',
        'filtered_subjects': '{count} subjects scored {relation} {value} {unit}: {subjects}.',
        'subject_percentage': '{subject}: {value} percent',
        'above': 'above', 'below': 'below', 'at_least': 'at least', 'at_most': 'at most',
        'none': 'none', 'percent_unit': 'percent', 'marks_unit': 'marks',
        'no_remaining_subjects': 'There are no remaining subjects in the record.',
    },
    'hi': {
        'understanding_fail': 'मैं आपका सवाल ठीक से समझ नहीं पाया। क्या आप फिर से पूछ सकते हैं?',
        'subset_total': '{student} के {subjects} में कुल {maximum} में से {total} अंक हैं।',
        'subset_percentage': '{student} का {subjects} में प्रतिशत {value} है।',
        'average': '{student} के {subjects} में प्रति विषय औसत {maximum} में से {value} अंक हैं।',
        'highest_subject': '{student} के दर्ज अंकों में सबसे अधिक {subjects} में {maximum} में से {score} हैं।',
        'compare': '{first} में {a}, और {second} में {b} अंक हैं। अंतर {difference} अंक है।',
        'compare_clarify': 'आप किन दो विषयों की तुलना करना चाहेंगे?',
        'shortfall': '{student} के {subjects} में {total} अंक हैं। {target} तक पहुँचने के लिए {missing} अतिरिक्त अंक चाहिए।',
        'invalid_target': 'इन विषयों के अधिकतम अंक {maximum} हैं। आप कौन सा लक्ष्य चाहते हैं?',
        'threshold_clarify': 'आप किस अंक या प्रतिशत की सीमा के बारे में पूछ रहे हैं?',
        'filtered_subjects': '{value} {unit} {relation} पाने वाले विषयों की संख्या {count} है: {subjects}।',
        'subject_percentage': '{subject} में {value} प्रतिशत',
        'above': 'से अधिक', 'below': 'से कम', 'at_least': 'या उससे अधिक', 'at_most': 'या उससे कम',
        'none': 'कोई नहीं', 'percent_unit': 'प्रतिशत', 'marks_unit': 'अंक',
        'no_remaining_subjects': 'रिकॉर्ड में कोई और विषय नहीं है।',
    },
    'kn': {
        'understanding_fail': 'ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಸರಿಯಾಗಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಕೇಳಬಹುದೇ?',
        'subset_total': '{student} ಅವರ {subjects} ವಿಷಯಗಳಲ್ಲಿ ಒಟ್ಟು {maximum}ರಲ್ಲಿ {total} ಅಂಕಗಳಿವೆ.',
        'subset_percentage': '{student} ಅವರ {subjects} ವಿಷಯಗಳಲ್ಲಿ ಶೇಕಡಾವಾರು {value}.',
        'average': '{student} ಅವರ {subjects} ವಿಷಯಗಳಲ್ಲಿ ಪ್ರತಿ ವಿಷಯದ ಸರಾಸರಿ {maximum}ರಲ್ಲಿ {value} ಅಂಕಗಳು.',
        'highest_subject': '{student} ಅವರ ದಾಖಲೆಯ ಅತ್ಯಧಿಕ ಅಂಕಗಳು {subjects} ವಿಷಯದಲ್ಲಿ {maximum}ರಲ್ಲಿ {score}.',
        'compare': '{first} ವಿಷಯದಲ್ಲಿ {a}, {second} ವಿಷಯದಲ್ಲಿ {b} ಅಂಕಗಳು. ವ್ಯತ್ಯಾಸ {difference} ಅಂಕಗಳು.',
        'compare_clarify': 'ಯಾವ ಎರಡು ವಿಷಯಗಳನ್ನು ಹೋಲಿಸಬೇಕು?',
        'shortfall': '{student} ಅವರ {subjects} ವಿಷಯಗಳಲ್ಲಿ {total} ಅಂಕಗಳಿವೆ. {target} ತಲುಪಲು {missing} ಹೆಚ್ಚುವರಿ ಅಂಕಗಳು ಬೇಕು.',
        'invalid_target': 'ಈ ವಿಷಯಗಳ ಗರಿಷ್ಠ ಅಂಕಗಳು {maximum}. ಯಾವ ಗುರಿಯನ್ನು ಬಳಸಬೇಕು?',
        'threshold_clarify': 'ಯಾವ ಅಂಕ ಅಥವಾ ಶೇಕಡಾವಾರು ಮಿತಿಯನ್ನು ಬಳಸಬೇಕು?',
        'filtered_subjects': '{value} {unit} {relation} ಪಡೆದ ವಿಷಯಗಳ ಸಂಖ್ಯೆ {count}: {subjects}.',
        'subject_percentage': '{subject} ವಿಷಯದಲ್ಲಿ ಶೇಕಡಾ {value}',
        'above': 'ಗಿಂತ ಹೆಚ್ಚು', 'below': 'ಗಿಂತ ಕಡಿಮೆ', 'at_least': 'ಅಥವಾ ಹೆಚ್ಚು', 'at_most': 'ಅಥವಾ ಕಡಿಮೆ',
        'none': 'ಯಾವುದೂ ಇಲ್ಲ', 'percent_unit': 'ಶೇಕಡಾ', 'marks_unit': 'ಅಂಕ',
        'no_remaining_subjects': 'ದಾಖಲೆಯಲ್ಲಿ ಉಳಿದ ವಿಷಯಗಳಿಲ್ಲ.',
    },
}
for _language, _phrases in QA_TEXT.items():
    TEXT[_language].update(_phrases)

SUBJECT_LABELS = {
    "en": {"maths": "Mathematics", "mathematics": "Mathematics", "science": "Science", "english": "English", "computer": "Computer"},
    "hi": {"maths": "गणित", "mathematics": "गणित", "science": "विज्ञान", "english": "अंग्रेज़ी", "computer": "कंप्यूटर"},
    "kn": {"maths": "ಗಣಿತ", "mathematics": "ಗಣಿತ", "science": "ವಿಜ್ಞಾನ", "english": "ಇಂಗ್ಲಿಷ್", "computer": "ಕಂಪ್ಯೂಟರ್"},
}


def phrase(language: str, key: str, **values) -> str:
    return TEXT.get(language, TEXT["en"])[key].format(**values)


def subject_label(language: str, subject: str) -> str:
    return SUBJECT_LABELS.get(language, SUBJECT_LABELS["en"]).get(subject, subject.replace("_", " ").title())


def menu_segments(text: str, college: str):
    from app.scripted_ivr import language_menu, opening_segments
    menu = language_menu()
    if text.endswith(menu):
        prefix = text[:-len(menu)].strip()
        return ([(prefix, 'en')] if prefix else []) + opening_segments()
    instructions = [('Press 1 for English.','en'),
                    ('हिंदी के लिए 2 दबाइए।','hi'),
                    ('ಕನ್ನಡಕ್ಕಾಗಿ 3 ಅನ್ನು ಒತ್ತಿ.','kn')]
    if text == phrase('en','choose_language',college=college):
        return [(f'Hello, this is an automated call from {college}.','en'),*instructions]
    if text == phrase('en','language_retry'):
        return instructions
    return None
