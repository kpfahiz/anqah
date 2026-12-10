"""TapIn product data (English + Arabic). Imported by build_product_pages.py.

Claims come only from what the TapIn owner confirmed (punch with an NFC/RFID card, a phone tap, QR, face or fingerprint)
and from a real TapIn monthly report (Downloads/attendance-2026-12.pdf/.xlsx): present / late / absent, attendance %,
late minutes, worked hours, "No OUT", punch count, class or department, schedules, a time zone, PDF and Excel export.
Not claimed: prices, the software stack, cloud/offline behaviour, payroll, or reader hardware specs.

The scroll story (`scroll`) plays Blender renders from images/products/tapin/seq/ (rendered by tools/tapin_blender/).
"""

TAPIN = {
    'slug': 'tapin',
    'seo': {
        'title': 'TapIn Time Attendance System | Card, Phone, Face &amp; Fingerprint | UAE, KSA, India',
        'description': 'TapIn attendance system for offices, schools and factories in UAE, Saudi Arabia &amp; India: punch in with an ID card, phone, QR, face or fingerprint &mdash; with late, absent and worked-hours reports in PDF &amp; Excel.',
        'keywords': 'time attendance system UAE, attendance system Saudi Arabia, attendance machine India, NFC attendance system, RFID attendance, card attendance machine, face recognition attendance, fingerprint attendance machine, QR attendance, school attendance system, student attendance, staff attendance software, employee attendance UAE, biometric attendance Dubai, attendance report Excel, late arrival tracking, TapIn',
        'og': 'og-tapin.jpg', 'app': None,  # platforms not confirmed: marked up as an installed Service
    },
    'name': 'TapIn',
    'category': 'Time Attendance System',
    'status': None,
    'logo': 'images/products/tapin-logo.png',
    'scene': None,
    'hero_img': 'tapin-hero.webp',
    'hero_alt': 'TapIn attendance terminal on a wall, confirming a card punch-in',
    'hero_tag': 'CARD // PHONE // FACE',
    'audience': ['Offices', 'Schools', 'Colleges', 'Factories', 'Warehouses', 'Clinics', 'Shops'],
    'scroll': {
        'frames': 240,
        'title': 'One tap. Every punch counted.',
        'intro': 'Scroll through a working day with TapIn &mdash; from the first tap at dawn to the month-end report.',
        'aria': '3D animation of a working day with TapIn: the TapIn mark outside an office at dawn, staff tapping in at the '
                'lobby reader with a card, phone, fingerprint and face, the punches streaming into monthly attendance bars, '
                'tapping out at sunset, and the monthly report on a laptop',
        # (from, to, tag, headline, text, [(label, from, to, format)], call to action)
        'beats': [
            (1, 24, 'TapIn', 'Every punch. Counted.',
             'TapIn is the attendance system at your door: one tap and the punch is on record.', [], False),
            (25, 55, 'Dawn', 'Before the first person walks in.',
             'One TapIn reader by the entrance, set up and ready for the day.', [('Clock', 450, 460, 'clock')], False),
            (56, 112, 'Morning rush', 'One tap at the door.',
             'Card, phone, fingerprint or face &mdash; everyone punches in as they pass. After their start time they are '
             'marked late, and the late minutes are counted.',
             [('Clock', 460, 560, 'clock'), ('In', 0, 138, 'int'), ('Late', 0, 9, 'int')], False),
            (113, 160, 'In one place', 'Every punch, in one place.',
             'Each punch is saved with the person, the method and the time &mdash; and the month&rsquo;s attendance '
             'builds itself, day by day.', [('Working days', 0, 22, 'int')], False),
            (161, 196, 'Sunset', 'Tap out. Hours add up.',
             'Every IN is paired with its OUT to give worked hours. A day with an IN but no OUT is flagged for you to check.',
             [('Clock', 1040, 1090, 'clock'), ('Worked today', 0, 1086, 'h'), ('No OUT', 0, 1, 'int')], False),
            (197, 222, 'Month end', 'The report is already done.',
             'Present, late and absent days, attendance %, late minutes and worked hours &mdash; per person and by '
             'department. Export it to PDF or Excel.', [('Attendance', 0, 98, 'pct'), ('Worked', 0, 1807, 'h')], False),
            (223, 240, 'TapIn', 'Who&rsquo;s in today?',
             'We mount TapIn at your entrance and set it up for your staff or students.', [], True),
        ],
    },
    'terminal': 'tapin punch --card 0142 --in|tapin report monthly --month=2026-12 --export=pdf,xlsx|tapin late --department=all',
    'statement': 'A tap-in, tap-out attendance system for offices, schools and factories &mdash; people punch in with an '
                 'ID card, their phone, a QR code, face or fingerprint, and TapIn turns every punch into late, absent and '
                 'worked-hours reports.',
    'facts': [('5', 'Ways to punch: card, phone, QR, face, fingerprint'), ('1 tap', 'To punch in or out'),
              ('IN / OUT', 'Paired into worked hours'), ('PDF &middot; Excel', 'Monthly reports')],
    'problem': 'Paper registers and spreadsheets are slow to fill in, easy to fake and painful to total at the end of the '
               'month &mdash; nobody knows who came in late, who left early or who forgot to sign out.',
    'solution': 'TapIn records every punch at the door with the person, the method and the time. It compares arrivals '
                'with each person&rsquo;s schedule, pairs IN and OUT into worked hours, and builds the monthly report for '
                'you, by class or department.',
    'features': [
        ('Card &amp; phone tap', 'Punch in and out by tapping an NFC / RFID ID card or a phone on the reader.'),
        ('QR, face &amp; fingerprint', 'Add QR codes, face recognition or fingerprint where a card is not enough.'),
        ('Schedules &amp; late arrivals', 'Set a schedule per person; late arrivals are marked and the late minutes added up.'),
        ('Worked hours', 'IN and OUT punches are paired into the hours worked each day and each month.'),
        ('Missing OUT flagged', 'Days with an IN but no OUT are counted, so forgotten punches are easy to fix.'),
        ('Present, late &amp; absent', 'Present, late and absent days, with an attendance percentage per person.'),
        ('Classes &amp; departments', 'Group people by class or department &mdash; for staff and for students.'),
        ('Monthly reports', 'Per person and overall totals for the month, in your own time zone.'),
        ('PDF &amp; Excel export', 'Download the report as a PDF to share or as Excel to work with.'),
    ],
    'steps': [
        'We mount the TapIn reader at your entrance and set it up.',
        'Add your staff or students, their class or department and their schedule, and register their card, phone, face or fingerprint.',
        'They tap in when they arrive and tap out when they leave.',
        'Open the monthly report &mdash; late minutes, absences and worked hours are already totalled &mdash; and export it to PDF or Excel.',
    ],
    'use_cases': ['Offices and company staff', 'Schools and colleges &mdash; students and teachers',
                  'Factories and warehouses with shifts', 'Clinics, shops and branches'],
    'benefits': ['No paper registers to total at month end', 'Late minutes and absences counted for you',
                 'Forgotten OUT punches flagged, not lost', 'Reports ready for payroll or the principal&rsquo;s office'],
    'tech': 'Each punch is saved with the person, the method (card, phone, QR, face or fingerprint) and the time. Reports '
            'pair IN and OUT punches into worked hours, compare arrival times with each person&rsquo;s schedule to count '
            'late minutes, mark absent days, flag days with no OUT and give an attendance percentage &mdash; per person, '
            'per class or department and overall, in your time zone. Reports export to PDF and Excel.',
    'privacy': None,
    'faq': [
        ('How do people punch in?', 'By tapping an NFC / RFID ID card or a phone on the TapIn reader. QR codes, face recognition and fingerprint are also supported.'),
        ('Can schools use TapIn for students?', 'Yes. People are grouped by class or department, so it works for students as well as teachers and office staff.'),
        ('Does it track late arrivals?', 'Yes. Each person has a schedule; anyone who punches in after it is marked late and the late minutes are added up for the month.'),
        ('What if someone forgets to tap out?', 'The day is flagged as &ldquo;No OUT&rdquo; in the report, so you can see it and correct it.'),
        ('Which reports do I get?', 'A monthly report with present, late and absent days, attendance %, late minutes, worked hours, missing OUTs and punches &mdash; per person and overall, as PDF or Excel.'),
        ('Do you install the readers?', 'Yes. We supply, mount and set up TapIn at your entrance and show your team how to use it.'),
    ],
}

TAPIN_AR = {
    'seo': {
        'title': 'نظام الحضور والانصراف TapIn | بطاقة وجوال ووجه وبصمة | الإمارات والسعودية والهند',
        'description': 'نظام TapIn للحضور والانصراف للمكاتب والمدارس والمصانع في الإمارات والسعودية والهند: سجّل الحضور ببطاقة أو جوال أو رمز QR أو الوجه أو البصمة &mdash; مع تقارير التأخير والغياب وساعات العمل بصيغة PDF و Excel.',
        'keywords': 'نظام حضور وانصراف الإمارات, نظام حضور السعودية, جهاز بصمة حضور, حضور بالبطاقة NFC, حضور RFID, حضور ببصمة الوجه, جهاز بصمة الإصبع, حضور برمز QR, نظام حضور المدارس, حضور الطلاب, حضور الموظفين, تقرير الحضور Excel, متابعة التأخير, TapIn',
    },
    'category': 'نظام الحضور والانصراف',
    'hero_alt': 'جهاز TapIn للحضور على الحائط يؤكد تسجيل الحضور بالبطاقة',
    'audience': ['المكاتب', 'المدارس', 'الكليات', 'المصانع', 'المستودعات', 'العيادات', 'المحلات'],
    'scroll': {
        'frames': 240,
        'title': 'لمسة واحدة. وكل بصمة محسوبة.',
        'intro': 'مرّر للأسفل لتعيش يوم عمل مع TapIn &mdash; من أول لمسة عند الفجر إلى تقرير نهاية الشهر.',
        'aria': 'رسوم ثلاثية الأبعاد ليوم عمل مع TapIn: شعار TapIn أمام مكتب عند الفجر، والموظفون يسجّلون الحضور عند جهاز '
                'الردهة بالبطاقة والجوال والبصمة والوجه، ثم تتدفق البصمات إلى أعمدة الحضور الشهرية، ثم الانصراف عند الغروب، '
                'ثم التقرير الشهري على حاسوب محمول',
        'beats': [
            (1, 24, 'TapIn', 'كل بصمة. محسوبة.',
             'TapIn هو نظام الحضور عند بابك: لمسة واحدة وتُسجَّل البصمة.', [], False),
            (25, 55, 'الفجر', 'قبل أن يدخل أول شخص.',
             'جهاز TapIn واحد عند المدخل، مُجهَّز وجاهز ليوم العمل.', [('الساعة', 450, 460, 'clock')], False),
            (56, 112, 'زحمة الصباح', 'لمسة واحدة عند الباب.',
             'بطاقة أو جوال أو بصمة أو وجه &mdash; يسجّل الجميع حضورهم أثناء مرورهم. ومن يصل بعد موعد بدايته يُسجَّل '
             'متأخرًا وتُحسب دقائق تأخيره.',
             [('الساعة', 460, 560, 'clock'), ('حاضر', 0, 138, 'int'), ('متأخر', 0, 9, 'int')], False),
            (113, 160, 'في مكان واحد', 'كل البصمات في مكان واحد.',
             'تُحفظ كل بصمة مع الشخص والطريقة والوقت &mdash; ويتكوّن حضور الشهر تلقائيًا يومًا بعد يوم.',
             [('أيام العمل', 0, 22, 'int')], False),
            (161, 196, 'الغروب', 'سجّل الانصراف. والساعات تُحسب.',
             'يُقرن كل حضور بانصرافه لحساب ساعات العمل. ويُعلَّم اليوم الذي فيه حضور دون انصراف لتراجعه.',
             [('الساعة', 1040, 1090, 'clock'), ('ساعات اليوم', 0, 1086, 'h'), ('دون انصراف', 0, 1, 'int')], False),
            (197, 222, 'نهاية الشهر', 'التقرير جاهز بالفعل.',
             'أيام الحضور والتأخير والغياب، ونسبة الحضور، ودقائق التأخير وساعات العمل &mdash; لكل شخص ولكل قسم. '
             'صدّره بصيغة PDF أو Excel.', [('نسبة الحضور', 0, 98, 'pct'), ('ساعات العمل', 0, 1807, 'h')], False),
            (223, 240, 'TapIn', 'من الحاضر اليوم؟',
             'نركّب TapIn عند مدخلك ونجهّزه لموظفيك أو طلابك.', [], True),
        ],
    },
    'statement': 'نظام حضور وانصراف باللمس للمكاتب والمدارس والمصانع &mdash; يسجّل الأشخاص حضورهم ببطاقة الهوية أو الجوال '
                 'أو رمز QR أو الوجه أو البصمة، ويحوّل TapIn كل تسجيل إلى تقارير التأخير والغياب وساعات العمل.',
    'facts': [('5', 'طرق للتسجيل: بطاقة وجوال و QR ووجه وبصمة'), ('لمسة', 'لتسجيل الحضور أو الانصراف'),
              ('حضور / انصراف', 'تُقرن لحساب ساعات العمل'), ('PDF &middot; Excel', 'تقارير شهرية')],
    'problem': 'دفاتر الحضور الورقية وجداول البيانات بطيئة وسهلة التلاعب ومتعبة في الجمع آخر الشهر &mdash; ولا أحد يعرف '
               'من تأخر ومن خرج مبكرًا ومن نسي تسجيل الانصراف.',
    'solution': 'يسجّل TapIn كل بصمة عند الباب مع الشخص والطريقة والوقت. ويقارن الوصول بجدول كل شخص، ويقرن الحضور '
                'بالانصراف لحساب ساعات العمل، ويُعدّ لك التقرير الشهري حسب الفصل أو القسم.',
    'features': [
        ('لمس البطاقة أو الجوال', 'سجّل الحضور والانصراف بلمس بطاقة هوية NFC / RFID أو جوال على الجهاز.'),
        ('QR والوجه والبصمة', 'أضف رموز QR أو التعرّف على الوجه أو البصمة حيث لا تكفي البطاقة.'),
        ('الجداول والتأخير', 'حدّد جدولًا لكل شخص؛ ويُعلَّم التأخير وتُجمع دقائقه.'),
        ('ساعات العمل', 'يُقرن الحضور بالانصراف لحساب ساعات العمل يوميًا وشهريًا.'),
        ('تنبيه نسيان الانصراف', 'تُحسب الأيام التي فيها حضور دون انصراف، فيسهل تصحيح البصمات المنسية.'),
        ('حضور وتأخير وغياب', 'أيام الحضور والتأخير والغياب، مع نسبة الحضور لكل شخص.'),
        ('الفصول والأقسام', 'جمّع الأشخاص حسب الفصل أو القسم &mdash; للموظفين وللطلاب.'),
        ('تقارير شهرية', 'إجماليات لكل شخص وللجميع خلال الشهر، بتوقيتك المحلي.'),
        ('تصدير PDF و Excel', 'نزّل التقرير بصيغة PDF للمشاركة أو Excel للعمل عليه.'),
    ],
    'steps': [
        'نركّب جهاز TapIn عند مدخلك ونجهّزه.',
        'أضف موظفيك أو طلابك وفصولهم أو أقسامهم وجداولهم، وسجّل بطاقاتهم أو جوالاتهم أو وجوههم أو بصماتهم.',
        'يلمسون الجهاز عند الوصول وعند المغادرة.',
        'افتح التقرير الشهري &mdash; دقائق التأخير والغياب وساعات العمل محسوبة مسبقًا &mdash; وصدّره بصيغة PDF أو Excel.',
    ],
    'use_cases': ['المكاتب وموظفو الشركات', 'المدارس والكليات &mdash; الطلاب والمعلمون',
                  'المصانع والمستودعات بنظام الورديات', 'العيادات والمحلات والفروع'],
    'benefits': ['لا دفاتر ورقية تُجمع آخر الشهر', 'دقائق التأخير والغياب محسوبة لك',
                 'الانصراف المنسي يُعلَّم ولا يضيع', 'تقارير جاهزة للرواتب أو لإدارة المدرسة'],
    'tech': 'تُحفظ كل بصمة مع الشخص والطريقة (بطاقة أو جوال أو QR أو وجه أو بصمة) والوقت. وتقرن التقارير الحضور بالانصراف '
            'لحساب ساعات العمل، وتقارن أوقات الوصول بجدول كل شخص لحساب دقائق التأخير، وتسجّل أيام الغياب، وتعلّم الأيام '
            'التي لا انصراف فيها، وتعطي نسبة الحضور &mdash; لكل شخص ولكل فصل أو قسم وللجميع، بتوقيتك المحلي. وتُصدَّر '
            'التقارير بصيغتي PDF و Excel.',
    'faq': [
        ('كيف يسجّل الأشخاص حضورهم؟', 'بلمس بطاقة هوية NFC / RFID أو جوال على جهاز TapIn. كما يدعم رموز QR والتعرّف على الوجه والبصمة.'),
        ('هل تستطيع المدارس استخدام TapIn للطلاب؟', 'نعم. يُجمَّع الأشخاص حسب الفصل أو القسم، فيعمل للطلاب كما يعمل للمعلمين والموظفين.'),
        ('هل يتابع التأخير؟', 'نعم. لكل شخص جدول؛ ومن يسجّل حضوره بعده يُعلَّم متأخرًا وتُجمع دقائق تأخيره خلال الشهر.'),
        ('ماذا لو نسي أحدهم تسجيل الانصراف؟', 'يُعلَّم اليوم في التقرير بأنه &laquo;دون انصراف&raquo;، فتراه وتصحّحه.'),
        ('ما التقارير التي أحصل عليها؟', 'تقرير شهري بأيام الحضور والتأخير والغياب ونسبة الحضور ودقائق التأخير وساعات العمل والانصراف المفقود وعدد البصمات &mdash; لكل شخص وللجميع، بصيغة PDF أو Excel.'),
        ('هل تركّبون الأجهزة؟', 'نعم. نوفّر TapIn ونركّبه ونجهّزه عند مدخلك، وندرّب فريقك على استخدامه.'),
    ],
}
