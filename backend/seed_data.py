"""
seed_data.py
-------------
Sample data inserted the first time the database is created:
  JOBS             -> 40 sample job listings (company names are fictional)
  FAQS             -> questions & answers used by the help-desk bot
  DEFAULT_SETTINGS -> admin "developer settings"
"""


def job(title, company, location, job_type, salary, skills, description):
    return dict(title=title, company=company, location=location, job_type=job_type,
                salary=salary, skills=skills, description=description)


JOBS = [
    job("Frontend Developer", "Nimbus Labs", "Bengaluru", "Full-time", "₹6–9 LPA",
        ["JavaScript", "HTML", "CSS", "React", "Git"],
        "Build clean, responsive user interfaces for our SaaS dashboard."),
    job("Junior React Developer", "PixelForge", "Remote", "Full-time", "₹4–6 LPA",
        ["React", "JavaScript", "CSS", "REST API"],
        "Create reusable React components and connect them to REST APIs."),
    job("Backend Developer (Python)", "Coreline Systems", "Hyderabad", "Full-time", "₹7–11 LPA",
        ["Python", "Flask", "SQL", "REST API", "Docker"],
        "Design APIs and database models for a fast-growing fintech product."),
    job("Full Stack Developer", "Greenleaf Digital", "Kochi", "Full-time", "₹6–10 LPA",
        ["JavaScript", "React", "Node.js", "MongoDB", "Git"],
        "Work across the MERN stack on client web applications."),
    job("Web Developer", "BlueOrbit Media", "Chennai", "Full-time", "₹3–5 LPA",
        ["HTML", "CSS", "JavaScript", "PHP", "WordPress"],
        "Build and maintain business websites and landing pages."),
    job("Software Engineer Trainee", "Quantix Solutions", "Pune", "Internship", "₹25k/month",
        ["Java", "Data Structures", "OOP", "SQL"],
        "6-month trainee program for fresh graduates with strong fundamentals."),
    job("Python Developer", "ByteHarbor", "Remote", "Full-time", "₹5–8 LPA",
        ["Python", "Django", "SQL", "Git"],
        "Develop and maintain Django web applications."),
    job("Java Backend Developer", "Ironclad Tech", "Bengaluru", "Full-time", "₹8–12 LPA",
        ["Java", "Spring Boot", "SQL", "REST API", "Git"],
        "Build microservices for an e-commerce platform."),
    job("Data Analyst", "InsightWave Analytics", "Mumbai", "Full-time", "₹5–8 LPA",
        ["SQL", "Excel", "Power BI", "Python", "Statistics"],
        "Turn business data into dashboards and actionable insights."),
    job("Junior Data Analyst", "Metricly", "Remote", "Full-time", "₹3.5–5 LPA",
        ["Excel", "SQL", "Data Visualization", "Communication"],
        "Prepare weekly reports and help teams understand their numbers."),
    job("Data Scientist", "Cognitiv AI", "Bengaluru", "Full-time", "₹10–16 LPA",
        ["Python", "Machine Learning", "Statistics", "Pandas", "SQL"],
        "Build predictive models for customer behaviour."),
    job("Machine Learning Engineer", "NeuralNest", "Hyderabad", "Full-time", "₹12–18 LPA",
        ["Python", "Machine Learning", "Deep Learning", "PyTorch", "Docker"],
        "Train, deploy and monitor ML models in production."),
    job("AI Intern", "Cognitiv AI", "Remote", "Internship", "₹20k/month",
        ["Python", "Machine Learning", "Generative AI"],
        "Experiment with LLMs and help build AI features."),
    job("DevOps Engineer", "CloudCrest", "Pune", "Full-time", "₹9–14 LPA",
        ["Linux", "Docker", "Kubernetes", "CI/CD", "AWS"],
        "Automate deployments and keep our infrastructure reliable."),
    job("Cloud Support Associate", "SkyGrid Services", "Chennai", "Full-time", "₹4–6 LPA",
        ["AWS", "Linux", "Networking", "Communication"],
        "Help customers solve cloud infrastructure issues."),
    job("Android Developer", "Appverse", "Kochi", "Full-time", "₹5–8 LPA",
        ["Kotlin", "Android", "Firebase", "REST API"],
        "Build and ship Android apps used by thousands of users."),
    job("Flutter Developer", "Appverse", "Remote", "Contract", "₹50k/month",
        ["Flutter", "Dart", "Firebase", "Git"],
        "Develop cross-platform mobile apps with Flutter."),
    job("iOS Developer", "Mobilia", "Bengaluru", "Full-time", "₹8–12 LPA",
        ["Swift", "iOS", "REST API", "Git"],
        "Create polished iOS experiences with SwiftUI."),
    job("UI/UX Designer", "Studio Mint", "Kochi", "Full-time", "₹4–7 LPA",
        ["Figma", "UI/UX Design", "Communication"],
        "Design wireframes, prototypes and user flows."),
    job("Graphic Designer", "BlueOrbit Media", "Chennai", "Full-time", "₹3–4.5 LPA",
        ["Photoshop", "Illustrator", "Canva"],
        "Create social media creatives and brand assets."),
    job("Digital Marketing Executive", "GrowthGarden", "Kochi", "Full-time", "₹3–5 LPA",
        ["Digital Marketing", "SEO", "Social Media Marketing", "Google Analytics"],
        "Plan and run online campaigns across channels."),
    job("SEO Specialist", "RankRise", "Remote", "Full-time", "₹4–6 LPA",
        ["SEO", "Google Analytics", "Content Writing", "WordPress"],
        "Improve organic search rankings for client websites."),
    job("Content Writer", "Wordsmith Co.", "Remote", "Part-time", "₹20k/month",
        ["Content Writing", "SEO", "Communication"],
        "Write blogs, website copy and newsletters."),
    job("Business Analyst", "Quantix Solutions", "Mumbai", "Full-time", "₹6–9 LPA",
        ["Business Analysis", "SQL", "Excel", "Communication", "Jira"],
        "Gather requirements and bridge business and tech teams."),
    job("Associate Project Manager", "Ironclad Tech", "Hyderabad", "Full-time", "₹8–11 LPA",
        ["Project Management", "Agile", "Communication", "Jira"],
        "Coordinate sprints and deliveries across teams."),
    job("Cybersecurity Analyst", "ShieldNet", "Bengaluru", "Full-time", "₹7–10 LPA",
        ["Cybersecurity", "Networking", "Linux", "Ethical Hacking"],
        "Monitor threats and respond to security incidents."),
    job("Network Engineer", "SkyGrid Services", "Chennai", "Full-time", "₹4–6 LPA",
        ["Networking", "Linux", "Problem Solving"],
        "Install, configure and troubleshoot network infrastructure."),
    job("QA Engineer", "TestPilot Labs", "Pune", "Full-time", "₹4–7 LPA",
        ["Software Testing", "Selenium", "Java", "Jira"],
        "Write test cases and automate regression tests."),
    job("Database Administrator", "Coreline Systems", "Hyderabad", "Full-time", "₹7–10 LPA",
        ["SQL", "PostgreSQL", "MySQL", "Linux"],
        "Maintain, tune and back up production databases."),
    job("Accounts Executive", "Ledgerline Finance", "Kochi", "Full-time", "₹2.5–4 LPA",
        ["Accounting", "Tally", "Excel", "GST"],
        "Manage day-to-day accounts, invoices and GST filing."),
    job("Financial Analyst", "Ledgerline Finance", "Mumbai", "Full-time", "₹6–9 LPA",
        ["Financial Analysis", "Excel", "Accounting", "Power BI"],
        "Build financial models and monthly performance reports."),
    job("HR Executive", "PeopleFirst HR", "Bengaluru", "Full-time", "₹3–5 LPA",
        ["Recruitment", "HR Management", "Communication", "Excel"],
        "Handle hiring, onboarding and employee records."),
    job("Sales Executive", "GrowthGarden", "Chennai", "Full-time", "₹3–5 LPA + incentives",
        ["Sales", "Communication", "Customer Service"],
        "Meet clients, close deals and grow the customer base."),
    job("Customer Support Executive", "HelpHive", "Remote", "Full-time", "₹2.5–3.5 LPA",
        ["Customer Service", "Communication", "Problem Solving"],
        "Resolve customer queries over chat and email."),
    job("Mechanical Design Engineer", "Forge Dynamics", "Coimbatore", "Full-time", "₹4–6 LPA",
        ["AutoCAD", "SolidWorks", "Problem Solving"],
        "Create 2D/3D designs for industrial equipment."),
    job("Embedded Systems Engineer", "Circuitry Labs", "Bengaluru", "Full-time", "₹6–9 LPA",
        ["C", "Embedded Systems", "IoT", "Linux"],
        "Develop firmware for smart IoT devices."),
    job("Python Intern", "ByteHarbor", "Remote", "Internship", "₹15k/month",
        ["Python", "Git", "Problem Solving"],
        "Learn by building internal tools with Python."),
    job("Web Development Intern", "PixelForge", "Kochi", "Internship", "₹10k/month",
        ["HTML", "CSS", "JavaScript"],
        "Assist in building websites for small businesses."),
    job("Power BI Developer", "InsightWave Analytics", "Remote", "Full-time", "₹6–9 LPA",
        ["Power BI", "SQL", "Excel", "Data Visualization"],
        "Design interactive business dashboards."),
    job("Node.js Developer", "Greenleaf Digital", "Bengaluru", "Full-time", "₹6–10 LPA",
        ["Node.js", "Express.js", "MongoDB", "REST API", "Git"],
        "Build scalable backend services with Node.js."),
]


FAQS = [
    dict(keywords="upload resume pdf file cv word docx doc image photo png jpg format",
         question="How do I upload my resume?",
         answer="Go to Dashboard → Resume, choose your file and click Upload. You can use PDF, Word "
                "(.docx / .doc), .odt, .rtf, .txt, or even a clear photo or screenshot (PNG, JPG, HEIC). "
                "Your skills are detected automatically and you can edit them anytime."),
    dict(keywords="match percentage percent score calculated",
         question="How is the match % calculated?",
         answer="Match % = (job skills you have ÷ total skills the job needs) × 100. "
                "For example, if a job needs 5 skills and you have 4, your match is 80%."),
    dict(keywords="forgot password reset change login",
         question="I forgot my password. What do I do?",
         answer="On the Login page click 'Forgot password?', enter your email and we'll send "
                "a reset link to your Gmail. The link is valid for 30 minutes."),
    dict(keywords="tracker skill learned progress mark",
         question="How does the skill tracker work?",
         answer="When you set a Dream Job, the skills you're missing are added to your Tracker. "
                "Mark each skill as 'Learning' or 'Learned'. When all are learned, you become qualified!"),
    dict(keywords="ats resume generate build download qualified",
         question="What is the ATS-friendly resume?",
         answer="Once you've learned every skill for your dream job, SkillBridge offers to build an "
                "ATS-friendly resume (simple layout, standard headings, no images or tables) that "
                "job-portal software can read easily. It's only created if you click 'Yes'."),
    dict(keywords="dream job wanted target enter manually role",
         question="How do I check a job I want?",
         answer="Open 'Dream Job', type any role (e.g. 'Data Analyst') and click Analyze. You'll see "
                "the skills needed, 2 skills to learn next, 1 skill to improve, and where to learn them."),
    dict(keywords="like save favourite favorite heart jobs",
         question="How do I save jobs?",
         answer="Click the ♥ button on any job. Saved jobs appear on your Dashboard and are used to "
                "suggest which skills to learn."),
    dict(keywords="dark light theme mode colour color",
         question="How do I switch dark / light mode?",
         answer="Use the ◐ button at the top right of any page. Your choice is remembered."),
    dict(keywords="skills wrong edit add remove detected",
         question="My skills were detected wrongly. How do I fix them?",
         answer="On the Dashboard you can add a skill with the input box or remove one by clicking × on its tag."),
    dict(keywords="contact human admin support ticket help",
         question="How do I contact a human?",
         answer="Use the 'Raise a ticket' form on this Help page. The admin will reply and you'll "
                "see the answer under 'My tickets'."),
    dict(keywords="data safe privacy secure password stored",
         question="Is my data safe?",
         answer="Passwords are never stored in plain text — they are hashed with bcrypt. "
                "Only you and the site admin can see your data."),
]


DEFAULT_SETTINGS = {
    "maintenance_mode": "0",        # 1 = only admins can use the site
    "allow_signups": "1",           # 0 = new accounts are disabled
    "announcement": "",             # banner text shown to all users
    "max_resume_mb": "5",           # biggest resume file allowed
    "bot_name": "SkillBot",         # help-desk bot name
}
