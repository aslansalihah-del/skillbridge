"""
skills_data.py
---------------
The "knowledge base" of SkillBridge:
  1. SKILLS     -> every skill the app can detect, with alternative spellings (aliases)
  2. ROLES      -> job roles and the skills each role needs (most important first)
  3. RESOURCES  -> free websites where each skill can be learned
"""
from urllib.parse import quote_plus

# ---------------------------------------------------------------------------
# 1. SKILLS: canonical name -> list of aliases (lower case) found in resumes
# ---------------------------------------------------------------------------
SKILLS = {
    # Programming languages
    "Python": ["python"],
    "Java": ["java", "core java"],
    "JavaScript": ["javascript", "js", "es6"],
    "TypeScript": ["typescript"],
    "C": ["c programming", "c language"],
    "C++": ["c++", "cpp"],
    "C#": ["c#", "c sharp", ".net", "dotnet"],
    "PHP": ["php"],
    "Kotlin": ["kotlin"],
    "Swift": ["swift"],
    "Dart": ["dart"],
    "R": ["r programming", "r language"],
    "Go": ["golang"],
    # Web
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Bootstrap": ["bootstrap"],
    "Tailwind CSS": ["tailwind", "tailwind css"],
    "React": ["react", "react.js", "reactjs"],
    "Redux": ["redux"],
    "Next.js": ["next.js", "nextjs"],
    "Angular": ["angular", "angularjs"],
    "Vue.js": ["vue", "vue.js", "vuejs"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Express.js": ["express", "express.js", "expressjs"],
    "Django": ["django"],
    "Flask": ["flask"],
    "Spring Boot": ["spring boot", "springboot", "spring framework"],
    "Laravel": ["laravel"],
    "WordPress": ["wordpress"],
    "REST API": ["rest api", "rest apis", "restful", "api development"],
    "GraphQL": ["graphql"],
    # Data / databases
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb", "mongo"],
    "Firebase": ["firebase"],
    "Excel": ["excel", "ms excel", "microsoft excel", "spreadsheets"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Data Visualization": ["data visualization", "data visualisation", "matplotlib", "seaborn"],
    "Statistics": ["statistics", "statistical analysis"],
    "Machine Learning": ["machine learning", "ml", "scikit-learn", "sklearn"],
    "Deep Learning": ["deep learning", "neural networks"],
    "TensorFlow": ["tensorflow", "keras"],
    "PyTorch": ["pytorch"],
    "NLP": ["nlp", "natural language processing"],
    "Computer Vision": ["computer vision", "opencv"],
    "Generative AI": ["generative ai", "genai", "llm", "llms", "prompt engineering"],
    # DevOps / cloud
    "Git": ["git", "github", "gitlab", "version control"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Google Cloud": ["gcp", "google cloud"],
    "Linux": ["linux", "unix", "bash", "shell scripting"],
    "CI/CD": ["ci/cd", "jenkins", "github actions", "continuous integration"],
    # Mobile
    "Android": ["android", "android studio"],
    "Flutter": ["flutter"],
    "iOS": ["ios", "swiftui"],
    # Security / networking
    "Cybersecurity": ["cybersecurity", "cyber security", "information security"],
    "Networking": ["networking", "computer networks", "tcp/ip", "ccna"],
    "Ethical Hacking": ["ethical hacking", "penetration testing", "pentesting"],
    # Testing
    "Software Testing": ["software testing", "manual testing", "test cases", "qa testing"],
    "Selenium": ["selenium"],
    # CS fundamentals
    "Data Structures": ["data structures", "dsa"],
    "Algorithms": ["algorithms"],
    "OOP": ["oop", "oops", "object oriented programming", "object-oriented programming"],
    "DBMS": ["dbms", "database management"],
    # Design
    "Figma": ["figma"],
    "UI/UX Design": ["ui/ux", "ui ux", "ux design", "ui design", "user experience", "wireframing", "prototyping"],
    "Photoshop": ["photoshop"],
    "Illustrator": ["illustrator"],
    "Canva": ["canva"],
    # Marketing / content
    "Digital Marketing": ["digital marketing"],
    "SEO": ["seo", "search engine optimization"],
    "Social Media Marketing": ["social media marketing", "social media"],
    "Google Analytics": ["google analytics"],
    "Content Writing": ["content writing", "copywriting", "blogging", "content creation"],
    # Business / finance / HR
    "Accounting": ["accounting", "bookkeeping"],
    "Tally": ["tally", "tally erp"],
    "GST": ["gst", "taxation"],
    "Financial Analysis": ["financial analysis", "financial modelling", "financial modeling"],
    "Sales": ["sales", "business development"],
    "Customer Service": ["customer service", "customer support", "client handling"],
    "Recruitment": ["recruitment", "talent acquisition", "hiring"],
    "HR Management": ["hr management", "human resources", "payroll"],
    "Project Management": ["project management"],
    "Agile": ["agile", "scrum", "kanban"],
    "Jira": ["jira"],
    "Business Analysis": ["business analysis", "requirements gathering"],
    # Engineering
    "AutoCAD": ["autocad"],
    "SolidWorks": ["solidworks"],
    "MATLAB": ["matlab"],
    "Embedded Systems": ["embedded systems", "embedded c", "microcontrollers", "arduino"],
    "IoT": ["iot", "internet of things"],
    # Soft skills
    "Communication": ["communication", "communication skills", "presentation skills"],
    "Teamwork": ["teamwork", "team player", "collaboration"],
    "Leadership": ["leadership", "team lead"],
    "Problem Solving": ["problem solving", "problem-solving", "analytical skills"],
    "Time Management": ["time management"],
}

# Single capital letters "C" and "R" are checked case-sensitively (see resume_parser.py)
CASE_SENSITIVE_SKILLS = {"C": "C", "R": "R"}

# ---------------------------------------------------------------------------
# 2. ROLES: role -> aliases + required skills (most important FIRST)
# ---------------------------------------------------------------------------
ROLES = {
    "Frontend Developer": {
        "aliases": ["front end developer", "frontend engineer", "ui developer", "react developer"],
        "skills": ["JavaScript", "HTML", "CSS", "React", "Git", "TypeScript", "REST API"],
    },
    "Backend Developer": {
        "aliases": ["back end developer", "backend engineer", "server side developer"],
        "skills": ["Python", "SQL", "REST API", "Git", "Node.js", "Docker", "Linux"],
    },
    "Full Stack Developer": {
        "aliases": ["full stack engineer", "fullstack developer", "mern developer", "web application developer"],
        "skills": ["JavaScript", "React", "Node.js", "SQL", "HTML", "CSS", "Git", "REST API"],
    },
    "Web Developer": {
        "aliases": ["website developer", "web designer"],
        "skills": ["HTML", "CSS", "JavaScript", "PHP", "MySQL", "WordPress", "Git"],
    },
    "Software Developer": {
        "aliases": ["software engineer", "sde", "programmer", "software development engineer"],
        "skills": ["Data Structures", "Algorithms", "Java", "OOP", "SQL", "Git", "Problem Solving"],
    },
    "Python Developer": {
        "aliases": ["python engineer", "django developer", "flask developer"],
        "skills": ["Python", "Django", "SQL", "REST API", "Git", "Flask", "Linux"],
    },
    "Java Developer": {
        "aliases": ["java engineer", "spring developer"],
        "skills": ["Java", "Spring Boot", "SQL", "OOP", "REST API", "Git", "Data Structures"],
    },
    "Data Analyst": {
        "aliases": ["business intelligence analyst", "bi analyst", "data analytics"],
        "skills": ["SQL", "Excel", "Python", "Data Visualization", "Power BI", "Statistics", "Tableau"],
    },
    "Data Scientist": {
        "aliases": ["data science", "ml scientist"],
        "skills": ["Python", "Machine Learning", "Statistics", "SQL", "Pandas", "Data Visualization", "Deep Learning"],
    },
    "Machine Learning Engineer": {
        "aliases": ["ml engineer", "ai engineer", "ai/ml engineer", "artificial intelligence engineer"],
        "skills": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "SQL", "Docker"],
    },
    "DevOps Engineer": {
        "aliases": ["site reliability engineer", "sre", "devops"],
        "skills": ["Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "Git", "Python"],
    },
    "Cloud Engineer": {
        "aliases": ["cloud architect", "aws engineer", "cloud administrator"],
        "skills": ["AWS", "Linux", "Networking", "Docker", "Azure", "Python", "Kubernetes"],
    },
    "Android Developer": {
        "aliases": ["android engineer", "mobile app developer", "mobile developer"],
        "skills": ["Kotlin", "Android", "Java", "Firebase", "REST API", "Git"],
    },
    "Flutter Developer": {
        "aliases": ["flutter engineer", "cross platform developer"],
        "skills": ["Flutter", "Dart", "Firebase", "REST API", "Git", "UI/UX Design"],
    },
    "iOS Developer": {
        "aliases": ["ios engineer", "iphone developer"],
        "skills": ["Swift", "iOS", "Git", "REST API", "UI/UX Design"],
    },
    "UI/UX Designer": {
        "aliases": ["ux designer", "ui designer", "product designer"],
        "skills": ["Figma", "UI/UX Design", "Communication", "HTML", "CSS", "Illustrator"],
    },
    "Graphic Designer": {
        "aliases": ["visual designer", "designer"],
        "skills": ["Photoshop", "Illustrator", "Canva", "Figma", "Communication"],
    },
    "Digital Marketing Executive": {
        "aliases": ["digital marketer", "marketing executive", "digital marketing specialist"],
        "skills": ["Digital Marketing", "SEO", "Social Media Marketing", "Google Analytics", "Content Writing", "Canva"],
    },
    "SEO Specialist": {
        "aliases": ["seo analyst", "seo executive"],
        "skills": ["SEO", "Google Analytics", "Content Writing", "Digital Marketing", "WordPress"],
    },
    "Content Writer": {
        "aliases": ["copywriter", "technical writer", "content creator"],
        "skills": ["Content Writing", "SEO", "Communication", "WordPress", "Social Media Marketing"],
    },
    "Business Analyst": {
        "aliases": ["ba", "business systems analyst"],
        "skills": ["Business Analysis", "SQL", "Excel", "Communication", "Power BI", "Agile", "Jira"],
    },
    "Project Manager": {
        "aliases": ["project coordinator", "scrum master", "program manager"],
        "skills": ["Project Management", "Agile", "Leadership", "Communication", "Jira", "Time Management"],
    },
    "Cybersecurity Analyst": {
        "aliases": ["security analyst", "soc analyst", "information security analyst", "ethical hacker"],
        "skills": ["Cybersecurity", "Networking", "Linux", "Ethical Hacking", "Python"],
    },
    "Network Engineer": {
        "aliases": ["network administrator", "system administrator", "it support engineer"],
        "skills": ["Networking", "Linux", "Cybersecurity", "Communication", "Problem Solving"],
    },
    "QA Engineer": {
        "aliases": ["test engineer", "software tester", "qa tester", "quality assurance engineer"],
        "skills": ["Software Testing", "Selenium", "Java", "SQL", "Jira", "Agile"],
    },
    "Database Administrator": {
        "aliases": ["dba", "database engineer", "sql developer"],
        "skills": ["SQL", "PostgreSQL", "MySQL", "DBMS", "Linux", "MongoDB"],
    },
    "Accountant": {
        "aliases": ["accounts executive", "junior accountant", "accounts assistant"],
        "skills": ["Accounting", "Tally", "Excel", "GST", "Financial Analysis"],
    },
    "Financial Analyst": {
        "aliases": ["finance analyst", "investment analyst"],
        "skills": ["Financial Analysis", "Excel", "Accounting", "Power BI", "Statistics"],
    },
    "HR Executive": {
        "aliases": ["hr recruiter", "recruiter", "human resources executive", "hr generalist"],
        "skills": ["Recruitment", "HR Management", "Communication", "Excel", "Teamwork"],
    },
    "Sales Executive": {
        "aliases": ["sales associate", "business development executive", "bde", "sales representative"],
        "skills": ["Sales", "Communication", "Customer Service", "Excel", "Leadership"],
    },
    "Customer Support Executive": {
        "aliases": ["customer service executive", "customer care executive", "support executive"],
        "skills": ["Customer Service", "Communication", "Problem Solving", "Excel", "Teamwork"],
    },
    "Mechanical Design Engineer": {
        "aliases": ["mechanical engineer", "design engineer", "cad engineer"],
        "skills": ["AutoCAD", "SolidWorks", "MATLAB", "Problem Solving", "Communication"],
    },
    "Embedded Systems Engineer": {
        "aliases": ["embedded engineer", "iot engineer", "firmware engineer"],
        "skills": ["C", "Embedded Systems", "IoT", "C++", "Linux"],
    },
}

# ---------------------------------------------------------------------------
# 3. RESOURCES: where each skill can be learned (all free)
# ---------------------------------------------------------------------------
RESOURCES = {
    "Python": [("W3Schools Python", "https://www.w3schools.com/python/"),
               ("Official Python Tutorial", "https://docs.python.org/3/tutorial/")],
    "Java": [("W3Schools Java", "https://www.w3schools.com/java/"),
             ("dev.java Learn", "https://dev.java/learn/")],
    "JavaScript": [("javascript.info", "https://javascript.info/"),
                   ("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide")],
    "TypeScript": [("TypeScript Handbook", "https://www.typescriptlang.org/docs/handbook/intro.html")],
    "HTML": [("MDN Learn HTML", "https://developer.mozilla.org/en-US/docs/Learn/HTML"),
             ("W3Schools HTML", "https://www.w3schools.com/html/")],
    "CSS": [("MDN Learn CSS", "https://developer.mozilla.org/en-US/docs/Learn/CSS"),
            ("W3Schools CSS", "https://www.w3schools.com/css/")],
    "React": [("React Official Tutorial", "https://react.dev/learn")],
    "Node.js": [("Node.js Learn", "https://nodejs.org/en/learn")],
    "Django": [("Django Tutorial", "https://docs.djangoproject.com/en/stable/intro/tutorial01/")],
    "Flask": [("Flask Tutorial", "https://flask.palletsprojects.com/en/stable/tutorial/")],
    "SQL": [("SQLBolt (interactive)", "https://sqlbolt.com/"),
            ("W3Schools SQL", "https://www.w3schools.com/sql/")],
    "Git": [("Learn Git Branching", "https://learngitbranching.js.org/"),
            ("Pro Git Book", "https://git-scm.com/book/en/v2")],
    "Docker": [("Docker Get Started", "https://docs.docker.com/get-started/")],
    "Kubernetes": [("Kubernetes Basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/")],
    "AWS": [("AWS Skill Builder", "https://skillbuilder.aws/")],
    "Azure": [("Microsoft Learn: Azure", "https://learn.microsoft.com/en-us/training/azure/")],
    "Linux": [("Linux Journey", "https://linuxjourney.com/")],
    "Machine Learning": [("Google ML Crash Course", "https://developers.google.com/machine-learning/crash-course"),
                         ("Kaggle Intro to ML", "https://www.kaggle.com/learn/intro-to-machine-learning")],
    "Pandas": [("Kaggle Pandas", "https://www.kaggle.com/learn/pandas")],
    "Data Visualization": [("Kaggle Data Visualization", "https://www.kaggle.com/learn/data-visualization")],
    "Statistics": [("Khan Academy Statistics", "https://www.khanacademy.org/math/statistics-probability")],
    "Power BI": [("Microsoft Learn: Power BI", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi")],
    "Excel": [("Excel Help & Training", "https://support.microsoft.com/en-us/excel")],
    "Data Structures": [("GeeksforGeeks DSA", "https://www.geeksforgeeks.org/learn-data-structures-and-algorithms-dsa-tutorial/")],
    "Algorithms": [("GeeksforGeeks DSA", "https://www.geeksforgeeks.org/learn-data-structures-and-algorithms-dsa-tutorial/")],
    "Figma": [("Figma Help Center", "https://help.figma.com/hc/en-us")],
    "Flutter": [("Flutter Get Started", "https://docs.flutter.dev/get-started")],
    "Android": [("Android Developer Courses", "https://developer.android.com/courses")],
    "Kotlin": [("Kotlin Docs", "https://kotlinlang.org/docs/getting-started.html")],
    "iOS": [("Apple SwiftUI Tutorials", "https://developer.apple.com/tutorials/swiftui")],
    "Swift": [("Apple SwiftUI Tutorials", "https://developer.apple.com/tutorials/swiftui")],
    "SEO": [("Google SEO Starter Guide", "https://developers.google.com/search/docs/fundamentals/seo-starter-guide")],
    "Digital Marketing": [("Google Skillshop", "https://skillshop.withgoogle.com/")],
    "Google Analytics": [("Google Skillshop", "https://skillshop.withgoogle.com/")],
    "Cybersecurity": [("TryHackMe", "https://tryhackme.com/")],
    "Ethical Hacking": [("TryHackMe", "https://tryhackme.com/")],
    "Networking": [("Cisco Networking Academy", "https://www.netacad.com/")],
}


def learning_links(skill):
    """Return a list of {title, url} where `skill` can be learned (always at least 2)."""
    links = [{"title": t, "url": u} for t, u in RESOURCES.get(skill, [])]
    q = quote_plus(f"learn {skill}")
    links.append({"title": "YouTube tutorials", "url": f"https://www.youtube.com/results?search_query={q}"})
    if len(links) < 3:
        links.append({"title": "Coursera courses", "url": f"https://www.coursera.org/search?query={quote_plus(skill)}"})
    return links


# Lower-case lookup: any alias -> canonical skill name
ALIAS_TO_SKILL = {}
for _name, _aliases in SKILLS.items():
    ALIAS_TO_SKILL[_name.lower()] = _name
    for _a in _aliases:
        ALIAS_TO_SKILL.setdefault(_a.lower(), _name)


def canonical_skill(text):
    """'reactjs' -> 'React'. Unknown skills are kept but tidied up."""
    t = (text or "").strip()
    if not t:
        return ""
    return ALIAS_TO_SKILL.get(t.lower(), t[:1].upper() + t[1:])
