-- SkillBridge database schema (PostgreSQL / Supabase)
-- Note: the backend also creates these tables automatically the first time it starts.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    phone TEXT DEFAULT '',
    skills TEXT DEFAULT '',
    is_blocked INTEGER DEFAULT 0,
    resume_decision TEXT DEFAULT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    file_name TEXT,
    raw_text TEXT,
    parsed_json TEXT,
    skills TEXT,
    uploaded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT,
    job_type TEXT,
    salary TEXT,
    skills TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS liked_jobs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,
    liked_at TEXT NOT NULL,
    UNIQUE (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS target_jobs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    required_skills TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS skill_tracker (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    skill TEXT NOT NULL,
    source TEXT,
    status TEXT NOT NULL DEFAULT 'to_learn',
    added_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (user_id, skill)
);

CREATE TABLE IF NOT EXISTS password_resets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    token_hash TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tickets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    admin_reply TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS faqs (
    id SERIAL PRIMARY KEY,
    keywords TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS activity (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

-- Sample jobs
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Frontend Developer', 'Nimbus Labs', 'Bengaluru', 'Full-time', '₹6–9 LPA', 'JavaScript, HTML, CSS, React, Git', 'Build clean, responsive user interfaces for our SaaS dashboard.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Junior React Developer', 'PixelForge', 'Remote', 'Full-time', '₹4–6 LPA', 'React, JavaScript, CSS, REST API', 'Create reusable React components and connect them to REST APIs.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Backend Developer (Python)', 'Coreline Systems', 'Hyderabad', 'Full-time', '₹7–11 LPA', 'Python, Flask, SQL, REST API, Docker', 'Design APIs and database models for a fast-growing fintech product.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Full Stack Developer', 'Greenleaf Digital', 'Kochi', 'Full-time', '₹6–10 LPA', 'JavaScript, React, Node.js, MongoDB, Git', 'Work across the MERN stack on client web applications.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Web Developer', 'BlueOrbit Media', 'Chennai', 'Full-time', '₹3–5 LPA', 'HTML, CSS, JavaScript, PHP, WordPress', 'Build and maintain business websites and landing pages.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Software Engineer Trainee', 'Quantix Solutions', 'Pune', 'Internship', '₹25k/month', 'Java, Data Structures, OOP, SQL', '6-month trainee program for fresh graduates with strong fundamentals.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Python Developer', 'ByteHarbor', 'Remote', 'Full-time', '₹5–8 LPA', 'Python, Django, SQL, Git', 'Develop and maintain Django web applications.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Java Backend Developer', 'Ironclad Tech', 'Bengaluru', 'Full-time', '₹8–12 LPA', 'Java, Spring Boot, SQL, REST API, Git', 'Build microservices for an e-commerce platform.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Data Analyst', 'InsightWave Analytics', 'Mumbai', 'Full-time', '₹5–8 LPA', 'SQL, Excel, Power BI, Python, Statistics', 'Turn business data into dashboards and actionable insights.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Junior Data Analyst', 'Metricly', 'Remote', 'Full-time', '₹3.5–5 LPA', 'Excel, SQL, Data Visualization, Communication', 'Prepare weekly reports and help teams understand their numbers.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Data Scientist', 'Cognitiv AI', 'Bengaluru', 'Full-time', '₹10–16 LPA', 'Python, Machine Learning, Statistics, Pandas, SQL', 'Build predictive models for customer behaviour.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Machine Learning Engineer', 'NeuralNest', 'Hyderabad', 'Full-time', '₹12–18 LPA', 'Python, Machine Learning, Deep Learning, PyTorch, Docker', 'Train, deploy and monitor ML models in production.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('AI Intern', 'Cognitiv AI', 'Remote', 'Internship', '₹20k/month', 'Python, Machine Learning, Generative AI', 'Experiment with LLMs and help build AI features.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('DevOps Engineer', 'CloudCrest', 'Pune', 'Full-time', '₹9–14 LPA', 'Linux, Docker, Kubernetes, CI/CD, AWS', 'Automate deployments and keep our infrastructure reliable.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Cloud Support Associate', 'SkyGrid Services', 'Chennai', 'Full-time', '₹4–6 LPA', 'AWS, Linux, Networking, Communication', 'Help customers solve cloud infrastructure issues.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Android Developer', 'Appverse', 'Kochi', 'Full-time', '₹5–8 LPA', 'Kotlin, Android, Firebase, REST API', 'Build and ship Android apps used by thousands of users.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Flutter Developer', 'Appverse', 'Remote', 'Contract', '₹50k/month', 'Flutter, Dart, Firebase, Git', 'Develop cross-platform mobile apps with Flutter.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('iOS Developer', 'Mobilia', 'Bengaluru', 'Full-time', '₹8–12 LPA', 'Swift, iOS, REST API, Git', 'Create polished iOS experiences with SwiftUI.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('UI/UX Designer', 'Studio Mint', 'Kochi', 'Full-time', '₹4–7 LPA', 'Figma, UI/UX Design, Communication', 'Design wireframes, prototypes and user flows.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Graphic Designer', 'BlueOrbit Media', 'Chennai', 'Full-time', '₹3–4.5 LPA', 'Photoshop, Illustrator, Canva', 'Create social media creatives and brand assets.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Digital Marketing Executive', 'GrowthGarden', 'Kochi', 'Full-time', '₹3–5 LPA', 'Digital Marketing, SEO, Social Media Marketing, Google Analytics', 'Plan and run online campaigns across channels.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('SEO Specialist', 'RankRise', 'Remote', 'Full-time', '₹4–6 LPA', 'SEO, Google Analytics, Content Writing, WordPress', 'Improve organic search rankings for client websites.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Content Writer', 'Wordsmith Co.', 'Remote', 'Part-time', '₹20k/month', 'Content Writing, SEO, Communication', 'Write blogs, website copy and newsletters.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Business Analyst', 'Quantix Solutions', 'Mumbai', 'Full-time', '₹6–9 LPA', 'Business Analysis, SQL, Excel, Communication, Jira', 'Gather requirements and bridge business and tech teams.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Associate Project Manager', 'Ironclad Tech', 'Hyderabad', 'Full-time', '₹8–11 LPA', 'Project Management, Agile, Communication, Jira', 'Coordinate sprints and deliveries across teams.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Cybersecurity Analyst', 'ShieldNet', 'Bengaluru', 'Full-time', '₹7–10 LPA', 'Cybersecurity, Networking, Linux, Ethical Hacking', 'Monitor threats and respond to security incidents.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Network Engineer', 'SkyGrid Services', 'Chennai', 'Full-time', '₹4–6 LPA', 'Networking, Linux, Problem Solving', 'Install, configure and troubleshoot network infrastructure.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('QA Engineer', 'TestPilot Labs', 'Pune', 'Full-time', '₹4–7 LPA', 'Software Testing, Selenium, Java, Jira', 'Write test cases and automate regression tests.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Database Administrator', 'Coreline Systems', 'Hyderabad', 'Full-time', '₹7–10 LPA', 'SQL, PostgreSQL, MySQL, Linux', 'Maintain, tune and back up production databases.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Accounts Executive', 'Ledgerline Finance', 'Kochi', 'Full-time', '₹2.5–4 LPA', 'Accounting, Tally, Excel, GST', 'Manage day-to-day accounts, invoices and GST filing.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Financial Analyst', 'Ledgerline Finance', 'Mumbai', 'Full-time', '₹6–9 LPA', 'Financial Analysis, Excel, Accounting, Power BI', 'Build financial models and monthly performance reports.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('HR Executive', 'PeopleFirst HR', 'Bengaluru', 'Full-time', '₹3–5 LPA', 'Recruitment, HR Management, Communication, Excel', 'Handle hiring, onboarding and employee records.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Sales Executive', 'GrowthGarden', 'Chennai', 'Full-time', '₹3–5 LPA + incentives', 'Sales, Communication, Customer Service', 'Meet clients, close deals and grow the customer base.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Customer Support Executive', 'HelpHive', 'Remote', 'Full-time', '₹2.5–3.5 LPA', 'Customer Service, Communication, Problem Solving', 'Resolve customer queries over chat and email.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Mechanical Design Engineer', 'Forge Dynamics', 'Coimbatore', 'Full-time', '₹4–6 LPA', 'AutoCAD, SolidWorks, Problem Solving', 'Create 2D/3D designs for industrial equipment.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Embedded Systems Engineer', 'Circuitry Labs', 'Bengaluru', 'Full-time', '₹6–9 LPA', 'C, Embedded Systems, IoT, Linux', 'Develop firmware for smart IoT devices.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Python Intern', 'ByteHarbor', 'Remote', 'Internship', '₹15k/month', 'Python, Git, Problem Solving', 'Learn by building internal tools with Python.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Web Development Intern', 'PixelForge', 'Kochi', 'Internship', '₹10k/month', 'HTML, CSS, JavaScript', 'Assist in building websites for small businesses.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Power BI Developer', 'InsightWave Analytics', 'Remote', 'Full-time', '₹6–9 LPA', 'Power BI, SQL, Excel, Data Visualization', 'Design interactive business dashboards.', '2026-12-06T00:00:00');
INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) VALUES ('Node.js Developer', 'Greenleaf Digital', 'Bengaluru', 'Full-time', '₹6–10 LPA', 'Node.js, Express.js, MongoDB, REST API, Git', 'Build scalable backend services with Node.js.', '2026-12-06T00:00:00');
