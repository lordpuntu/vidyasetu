"""
VidyaSetu – Comprehensive Curriculum & Educational Seeder
Populates Classes 1–12 (including I PUC and II PUC with Science, Commerce, and Arts streams),
Subjects, Chapters, Topics, Learning Modules, Sample Resources, Video Lessons, and 5 Supported Languages.
"""
from extensions import db
from app.models.curriculum import AcademicYear, SyllabusVersion, SchoolClass, Stream, Subject, Chapter, Topic, LearningModule
from app.models.translation import Language
from app.models.resource import Resource, VideoLesson
from app.models.audio import AudioResource
from app.models.user import User, Role

def seed_curriculum_and_library():
    # 1. Languages
    languages = [
        {"code": "en", "name": "English", "native_name": "English", "tts_voice_code": "en-IN"},
        {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ", "tts_voice_code": "kn-IN"},
        {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "tts_voice_code": "hi-IN"},
        {"code": "te", "name": "Telugu", "native_name": "తెలుగు", "tts_voice_code": "te-IN"},
        {"code": "ta", "name": "Tamil", "native_name": "தமிழ்", "tts_voice_code": "ta-IN"},
    ]
    for lang in languages:
        if not Language.query.filter_by(code=lang["code"]).first():
            db.session.add(Language(**lang))
    db.session.commit()

    # 2. Academic Year & Syllabus
    ay = AcademicYear.query.filter_by(code="2025-2026").first()
    if not ay:
        ay = AcademicYear(code="2025-2026", title="Academic Year 2025-2026", is_current=True)
        db.session.add(ay)
        db.session.commit()

    syll = SyllabusVersion.query.filter_by(version_name="Standard-2025").first()
    if not syll:
        syll = SyllabusVersion(version_name="Standard-2025", academic_year_id=ay.id, is_active=True, description="Official 2025-26 Curricular Reference")
        db.session.add(syll)
        db.session.commit()

    # 3. Streams for Classes 11 & 12
    streams_data = [
        {"code": "science", "name": "Science", "description": "Physics, Chemistry, Mathematics, Biology, Computer Science"},
        {"code": "commerce", "name": "Commerce", "description": "Accountancy, Business Studies, Economics, Statistics"},
        {"code": "arts", "name": "Arts / Humanities", "description": "History, Political Science, Sociology, Geography"},
    ]
    stream_objs = {}
    for s in streams_data:
        obj = Stream.query.filter_by(code=s["code"]).first()
        if not obj:
            obj = Stream(**s)
            db.session.add(obj)
            db.session.flush()
        stream_objs[s["code"]] = obj
    db.session.commit()

    # 4. Classes 1 to 12
    class_objs = {}
    for c_num in range(1, 13):
        existing = SchoolClass.query.filter_by(class_number=c_num).first()
        if not existing:
            if c_num <= 5:
                stage = "Primary (Classes 1-5)"
                name = f"Class {c_num}"
                has_streams = False
            elif c_num <= 8:
                stage = "Middle School (Classes 6-8)"
                name = f"Class {c_num}"
                has_streams = False
            elif c_num <= 10:
                stage = "Secondary (Classes 9-10)"
                name = f"Class {c_num}"
                has_streams = False
            elif c_num == 11:
                stage = "Senior Secondary / I PUC"
                name = "Class 11 (I PUC)"
                has_streams = True
            else:
                stage = "Senior Secondary / II PUC"
                name = "Class 12 (II PUC)"
                has_streams = True
            existing = SchoolClass(class_number=c_num, name=name, stage=stage, has_streams=has_streams)
            db.session.add(existing)
            db.session.flush()
        class_objs[c_num] = existing
    db.session.commit()

    # 5. Core Subjects for Classes 1-10 and Streams for 11-12
    # Ensure superadmin exists for resource association
    admin_user = User.query.filter_by(username="superadmin").first()
    admin_id = admin_user.id if admin_user else 1

    subjects_blueprint = [
        # Class 10 (Secondary flagship)
        {"class": 10, "stream": None, "code": "C10-MATH", "name": "Mathematics", "icon": "📐", "color": "#2563EB",
         "chapters": [
             ("Real Numbers", "Fundamental Theorem of Arithmetic, Euclid's Division Lemma, Decimal representations of rational numbers."),
             ("Polynomials", "Geometrical meaning of zeroes, Relationship between zeroes and coefficients of quadratic polynomials."),
             ("Quadratic Equations", "Standard form of a quadratic equation, Solutions by factorization and quadratic formula, Nature of roots."),
             ("Triangles & Geometry", "Similar figures, Similarity of triangles, Criteria for similarity, Areas of similar triangles."),
             ("Trigonometry", "Trigonometric ratios of acute angles, Values for 0, 30, 45, 60 and 90 degrees, Trigonometric identities.")
         ]},
        {"class": 10, "stream": None, "code": "C10-SCI", "name": "Science", "icon": "🔬", "color": "#059669",
         "chapters": [
             ("Chemical Reactions and Equations", "Chemical equations, Types of reactions: combination, decomposition, displacement, double displacement, oxidation and reduction."),
             ("Acids, Bases and Salts", "Definitions, Properties, Neutralization, pH scale in everyday life, Preparation and uses of common salts."),
             ("Life Processes", "Nutrition in plants and animals, Respiration, Transportation in human beings and plants, Excretion in human beings."),
             ("Light – Reflection and Refraction", "Reflection by spherical mirrors, Mirror formula, Refraction through glass slab, Lens formula, Power of a lens."),
             ("Electricity", "Electric current and circuit, Ohm's law, Resistance, Series and parallel resistors, Heating effect of electric current.")
         ]},
        {"class": 10, "stream": None, "code": "C10-SOC", "name": "Social Science", "icon": "🌍", "color": "#D97706",
         "chapters": [
             ("Resources and Development", "Types of resources, Resource planning in India, Land resources and degradation, Soil as a resource."),
             ("Federalism", "What is federalism, What makes India a federal country, How is federalism practised, Decentralization in India."),
             ("Money and Credit", "Money as a medium of exchange, Modern forms of money, Loan activities of banks, Terms of credit.")
         ]},
        # Class 12 / II PUC (Science stream)
        {"class": 12, "stream": "science", "code": "C12-PHYS", "name": "Physics", "icon": "⚡", "color": "#7C3AED",
         "chapters": [
             ("Electric Charges and Fields", "Electric charge, Conductors and insulators, Coulomb's Law, Electric field, Electric flux, Gauss's Law and applications."),
             ("Electrostatic Potential and Capacitance", "Electric potential, Potential due to a point charge, Equipotential surfaces, Capacitors and capacitance, Energy stored."),
             ("Current Electricity", "Electric current, Ohm's Law, Drift of electrons and resistivity, Kirchhoff's Rules, Wheatstone bridge, Potentiometer.")
         ]},
        {"class": 12, "stream": "science", "code": "C12-CHEM", "name": "Chemistry", "icon": "🧪", "color": "#0891B2",
         "chapters": [
             ("Solutions", "Types of solutions, Expression of concentration, Solubility of gases and solids, Raoult's Law, Colligative properties and determination of molar mass."),
             ("Electrochemistry", "Redox reactions, Conductance in electrolytic solutions, Nernst equation, Electrochemical cells, Fuel cells and corrosion.")
         ]},
        # Class 12 / II PUC (Commerce stream)
        {"class": 12, "stream": "commerce", "code": "C12-ACCT", "name": "Accountancy", "icon": "📊", "color": "#059669",
         "chapters": [
             ("Accounting for Partnership: Basic Concepts", "Nature of partnership, Partnership deed, Maintenance of capital accounts of partners, Distribution of profit, Past adjustments."),
             ("Financial Statements of a Company", "Balance sheet, Statement of Profit and Loss, Financial analysis tools, Ratio analysis.")
         ]},
        # Class 5 (Primary flagship)
        {"class": 5, "stream": None, "code": "C5-MATH", "name": "Mathematics", "icon": "🔢", "color": "#2563EB",
         "chapters": [
             ("Shapes and Angles", "Recognizing angles in surroundings, Right angle, obtuse and acute angles, Angles in clocks."),
             ("How Many Squares?", "Counting area by unit squares, Finding perimeter of rectilinear figures, Tile patterns."),
             ("Parts and Wholes", "Fractions as parts of a shape, Equivalent fractions, Simple fraction additions.")
         ]},
        {"class": 5, "stream": None, "code": "C5-EVS", "name": "Environmental Studies (EVS)", "icon": "🌱", "color": "#059669",
         "chapters": [
             ("Super Senses", "Amazing senses of sight, smell and hearing in animals, Protecting animal habitats."),
             ("A Snake Charmer's Story", "Poisonous and non-poisonous snakes in India, First aid for snakebites, Government protection laws.")
         ]}
    ]

    for s_info in subjects_blueprint:
        c_obj = class_objs[s_info["class"]]
        st_obj = stream_objs[s_info["stream"]] if s_info["stream"] else None
        st_id = st_obj.id if st_obj else None

        subj = Subject.query.filter_by(code=s_info["code"], class_id=c_obj.id).first()
        if not subj:
            subj = Subject(
                code=s_info["code"],
                name=s_info["name"],
                class_id=c_obj.id,
                stream_id=st_id,
                icon=s_info["icon"],
                color=s_info["color"]
            )
            db.session.add(subj)
            db.session.flush()

        for c_idx, (c_title, c_summary) in enumerate(s_info["chapters"], start=1):
            ch = Chapter.query.filter_by(subject_id=subj.id, chapter_number=c_idx).first()
            if not ch:
                ch = Chapter(subject_id=subj.id, chapter_number=c_idx, title=c_title, summary=c_summary)
                db.session.add(ch)
                db.session.flush()

            # Create a sample topic
            top = Topic.query.filter_by(chapter_id=ch.id, topic_number=1).first()
            if not top:
                top = Topic(chapter_id=ch.id, topic_number=1, title=f"Core Concepts of {c_title}", content_text=c_summary)
                db.session.add(top)
                db.session.flush()

            # Create an approved Learning Module for RAG & Quiz Eligibility
            mod_code = f"MOD-{subj.code}-CH{c_idx}"
            mod = LearningModule.query.filter_by(code=mod_code).first()
            if not mod:
                mod = LearningModule(
                    code=mod_code,
                    title=f"Module {c_idx}: {c_title}",
                    chapter_id=ch.id,
                    topic_id=top.id,
                    syllabus_version_id=syll.id,
                    summary=c_summary,
                    learning_objectives=["Understand key principles", "Master definitions and formulas", "Solve practical questions"],
                    content_text=f"{c_title} provides essential foundation: {c_summary}. Students must understand the fundamental theorems and applications in detail.",
                    required_reading_pages=4,
                    required_video_minutes=10,
                    is_active=True
                )
                db.session.add(mod)
                db.session.flush()

            # Create an approved Textbook / Study Material Resource
            res = Resource.query.filter_by(class_id=c_obj.id, subject_id=subj.id, chapter_id=ch.id, resource_type="textbook").first()
            if not res:
                res = Resource(
                    title=f"Chapter {c_idx} Comprehensive Notes – {c_title}",
                    description=f"Detailed study material and textbook notes covering {c_title} for {c_obj.name}.",
                    resource_type="notes",
                    file_path=None, # In-browser reader will display extracted/structured content
                    page_count=6,
                    class_id=c_obj.id,
                    stream_id=st_id,
                    subject_id=subj.id,
                    chapter_id=ch.id,
                    topic_id=top.id,
                    language="en",
                    contributor_id=admin_id,
                    approval_status="approved",
                    extracted_text=f"Chapter {c_idx}: {c_title}\n\nSummary:\n{c_summary}\n\nKey Concepts:\n1. Core definitions and formulas.\n2. Solved examples with step-by-step reasoning.\n3. Common misconceptions and exam tips.",
                    download_allowed=True
                )
                db.session.add(res)

            # Create an approved Video Lesson
            vid = VideoLesson.query.filter_by(class_id=c_obj.id, subject_id=subj.id, chapter_id=ch.id).first()
            if not vid:
                vid = VideoLesson(
                    title=f"Video Lecture: {c_title} Explained",
                    description=f"Concept walkthrough and step-by-step problem breakdown for {c_title}.",
                    video_url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                    duration_seconds=600,
                    class_id=c_obj.id,
                    subject_id=subj.id,
                    chapter_id=ch.id,
                    topic_id=top.id,
                    language="en",
                    contributor_id=admin_id,
                    approval_status="approved"
                )
                db.session.add(vid)

            # Create an approved Audio Resource
            aud = AudioResource.query.filter_by(class_id=c_obj.id, subject_id=subj.id, chapter_id=ch.id).first()
            if not aud:
                aud = AudioResource(
                    title=f"Audio Summary: {c_title}",
                    description=f"Listen to an audio walkthrough of {c_title} anywhere on your phone or computer.",
                    audio_file_path="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
                    duration_seconds=360,
                    class_id=c_obj.id,
                    subject_id=subj.id,
                    chapter_id=ch.id,
                    language="en",
                    contributor_id=admin_id,
                    approval_status="approved"
                )
                db.session.add(aud)

    db.session.commit()
    print("[SUCCESS] Curriculum, library resources, videos, and audio seeded successfully!")
