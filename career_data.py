
# Career Data for CareerAI Recommendation System

career_data = {

    "Software Developer": {
        "interests": ["Programming"],
        "subjects": ["Computer Science", "Mathematics"],
        "description": "Software developers create websites, mobile applications and computer programs.",
        "skills": ["Python", "Programming", "Problem Solving"],
        "opportunities": ["Software Engineer", "Web Developer", "App Developer"]
    },

    "Web Developer": {
        "interests": ["Programming", "Designing"],
        "subjects": ["Computer Science", "Arts"],
        "description": "Web developers build and maintain websites and web applications.",
        "skills": ["HTML", "CSS", "JavaScript"],
        "opportunities": ["Frontend Developer", "Backend Developer", "Full Stack Developer"]
    },

    "Mobile App Developer": {
        "interests": ["Programming"],
        "subjects": ["Computer Science", "Mathematics"],
        "description": "Mobile app developers create applications for smartphones and tablets.",
        "skills": ["Java", "Kotlin", "Flutter"],
        "opportunities": ["Android Developer", "iOS Developer", "App Engineer"]
    },

    "AI Engineer": {
        "interests": ["Programming", "Data Analysis"],
        "subjects": ["Computer Science", "Mathematics"],
        "description": "AI engineers develop intelligent systems that can perform tasks using artificial intelligence.",
        "skills": ["Python", "Machine Learning", "Mathematics"],
        "opportunities": ["AI Developer", "AI Engineer", "AI Research Assistant"]
    },

    "Machine Learning Engineer": {
        "interests": ["Programming", "Data Analysis"],
        "subjects": ["Mathematics", "Computer Science"],
        "description": "Machine learning engineers develop systems that learn patterns from data.",
        "skills": ["Python", "Statistics", "Machine Learning"],
        "opportunities": ["ML Engineer", "AI Engineer", "ML Developer"]
    },

    "Data Analyst": {
        "interests": ["Data Analysis"],
        "subjects": ["Mathematics", "Computer Science"],
        "description": "Data analysts study information and use data to help organizations make decisions.",
        "skills": ["Excel", "Python", "Data Analysis"],
        "opportunities": ["Data Analyst", "Business Analyst", "Data Associate"]
    },

    "Data Scientist": {
        "interests": ["Data Analysis", "Programming"],
        "subjects": ["Mathematics", "Computer Science", "Physics"],
        "description": "Data scientists analyze large datasets to discover useful patterns and insights.",
        "skills": ["Python", "Statistics", "Data Visualization"],
        "opportunities": ["Data Scientist", "Research Analyst", "Data Specialist"]
    },

    "Database Administrator": {
        "interests": ["Data Analysis", "Programming"],
        "subjects": ["Computer Science", "Mathematics"],
        "description": "Database administrators manage and maintain organizational databases.",
        "skills": ["SQL", "Database Management", "Problem Solving"],
        "opportunities": ["Database Administrator", "SQL Developer", "Database Engineer"]
    },

    "Graphic Designer": {
        "interests": ["Designing"],
        "subjects": ["Arts"],
        "description": "Graphic designers create visual designs for websites, advertisements and brands.",
        "skills": ["Creativity", "Color Theory", "Design Software"],
        "opportunities": ["Graphic Designer", "Visual Designer", "Brand Designer"]
    },

    "UI UX Designer": {
        "interests": ["Designing"],
        "subjects": ["Arts", "Computer Science"],
        "description": "UI and UX designers create user-friendly and attractive digital experiences.",
        "skills": ["Creativity", "Figma", "User Research"],
        "opportunities": ["UI Designer", "UX Designer", "Product Designer"]
    },

    "Animator": {
        "interests": ["Designing"],
        "subjects": ["Arts"],
        "description": "Animators create moving visuals for films, games and digital media.",
        "skills": ["Drawing", "Animation", "Creativity"],
        "opportunities": ["2D Animator", "3D Animator", "Motion Designer"]
    },

    "Game Developer": {
        "interests": ["Programming", "Designing"],
        "subjects": ["Computer Science", "Mathematics", "Arts"],
        "description": "Game developers design and build interactive computer and mobile games.",
        "skills": ["Programming", "Game Design", "Problem Solving"],
        "opportunities": ["Game Programmer", "Game Designer", "Game Developer"]
    },

    "Cybersecurity Analyst": {
        "interests": ["Cybersecurity"],
        "subjects": ["Computer Science", "Physics"],
        "description": "Cybersecurity analysts help protect computer systems and information from digital threats.",
        "skills": ["Networking", "Problem Solving", "Security Fundamentals"],
        "opportunities": ["Security Analyst", "Security Associate", "Network Security Analyst"]
    },

    "Network Engineer": {
        "interests": ["Cybersecurity", "Programming"],
        "subjects": ["Computer Science", "Physics"],
        "description": "Network engineers build and maintain computer networks.",
        "skills": ["Networking", "Network Administration", "Troubleshooting"],
        "opportunities": ["Network Engineer", "Network Administrator", "IT Support Engineer"]
    },

    "Cloud Engineer": {
        "interests": ["Programming", "Cybersecurity"],
        "subjects": ["Computer Science", "Mathematics"],
        "description": "Cloud engineers manage cloud computing systems and online infrastructure.",
        "skills": ["Cloud Computing", "Linux", "Networking"],
        "opportunities": ["Cloud Engineer", "Cloud Administrator", "DevOps Engineer"]
    },

    "Physics Researcher": {
        "interests": ["Data Analysis", "Programming"],
        "subjects": ["Physics", "Mathematics"],
        "description": "Physics researchers study scientific problems and explore how the physical world works.",
        "skills": ["Research", "Mathematics", "Scientific Analysis"],
        "opportunities": ["Research Assistant", "Physics Researcher", "Science Educator"]
    },

    "Mathematics Teacher": {
        "interests": ["Data Analysis"],
        "subjects": ["Mathematics"],
        "description": "Mathematics teachers explain mathematical concepts and help students learn.",
        "skills": ["Communication", "Mathematics", "Teaching"],
        "opportunities": ["Math Teacher", "Tutor", "Lecturer"]
    },

    "Accountant": {
        "interests": ["Data Analysis"],
        "subjects": ["Mathematics"],
        "description": "Accountants maintain financial records and prepare financial reports.",
        "skills": ["Accounting", "Excel", "Financial Analysis"],
        "opportunities": ["Accountant", "Accounts Assistant", "Finance Officer"]
    },

    "Architect": {
        "interests": ["Designing"],
        "subjects": ["Arts", "Mathematics", "Physics"],
        "description": "Architects design buildings and plan functional spaces.",
        "skills": ["Creativity", "Drawing", "Design"],
        "opportunities": ["Architect", "Architectural Designer", "CAD Designer"]
    },

    "Digital Marketing Specialist": {
        "interests": ["Designing", "Data Analysis"],
        "subjects": ["Arts", "Mathematics"],
        "description": "Digital marketing specialists promote products and services through online platforms.",
        "skills": ["Communication", "SEO", "Marketing"],
        "opportunities": ["Digital Marketer", "SEO Specialist", "Social Media Manager"]
    }
}


# --------------------------------------------------
# COMPANY DIRECTORY
# These are example employers related to each career.
# Careers pages show vacancies when published by companies.
# --------------------------------------------------

def make_company(name, country, roles, website, careers):
    return {
        "name": name,
        "country": country,
        "roles": roles,
        "website": website,
        "careers": careers
    }


companies_by_career = {

    "Software Developer": [
        make_company(
            "Systems Limited", "Pakistan",
            "Software Engineer, Application Developer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "10Pearls", "Pakistan / International",
            "Software Engineer, Backend Developer",
            "https://10pearls.com/",
            "https://10pearls.applytojob.com/"
        ),
        make_company(
            "Microsoft", "International",
            "Software Engineer, Software Developer",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        ),
        make_company(
            "IBM", "International",
            "Software Developer, Software Engineer",
            "https://www.ibm.com/",
            "https://www.ibm.com/careers"
        )
    ],

    "Web Developer": [
        make_company(
            "Systems Limited", "Pakistan",
            "Web Developer, Frontend Developer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "10Pearls", "Pakistan / International",
            "Frontend Developer, Backend Developer",
            "https://10pearls.com/",
            "https://10pearls.applytojob.com/"
        ),
        make_company(
            "Shopify", "International",
            "Web Developer, Web Engineer",
            "https://www.shopify.com/",
            "https://www.shopify.com/careers"
        ),
        make_company(
            "Adobe", "International",
            "Web Engineer, Frontend Engineer",
            "https://www.adobe.com/",
            "https://careers.adobe.com/"
        )
    ],

    "Mobile App Developer": [
        make_company(
            "10Pearls", "Pakistan / International",
            "Mobile App Developer, Flutter Developer",
            "https://10pearls.com/",
            "https://10pearls.applytojob.com/"
        ),
        make_company(
            "Arbisoft", "Pakistan",
            "Mobile Application Developer, Software Engineer",
            "https://arbisoft.com/",
            "https://arbisoft.com/careers"
        ),
        make_company(
            "Apple", "International",
            "iOS Developer, Software Engineer",
            "https://www.apple.com/",
            "https://jobs.apple.com/"
        ),
        make_company(
            "Google", "International",
            "Android Developer, Mobile Engineer",
            "https://www.google.com/",
            "https://careers.google.com/"
        )
    ],

    "AI Engineer": [
        make_company(
            "Systems Limited", "Pakistan",
            "AI Engineer, AI Developer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "Jazz", "Pakistan",
            "AI Specialist, Data and Technology Roles",
            "https://jazz.com.pk/",
            "https://careers.jazzworld.com.pk/"
        ),
        make_company(
            "Microsoft", "International",
            "AI Engineer, Applied Scientist",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        ),
        make_company(
            "NVIDIA", "International",
            "AI Engineer, AI Researcher",
            "https://www.nvidia.com/",
            "https://www.nvidia.com/en-us/about-nvidia/careers/"
        )
    ],

    "Machine Learning Engineer": [
        make_company(
            "NETSOL Technologies", "Pakistan",
            "Machine Learning and Software Roles",
            "https://www.netsoltech.com/",
            "https://careers.netsoltech.com/openings/"
        ),
        make_company(
            "Systems Limited", "Pakistan",
            "Machine Learning Engineer, AI Engineer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "Google", "International",
            "Machine Learning Engineer, Research Engineer",
            "https://www.google.com/",
            "https://careers.google.com/"
        ),
        make_company(
            "IBM", "International",
            "AI Engineer, Machine Learning Specialist",
            "https://www.ibm.com/",
            "https://www.ibm.com/careers"
        )
    ],

    "Data Analyst": [
        make_company(
            "Jazz", "Pakistan",
            "Data Analyst, Business Analyst",
            "https://jazz.com.pk/",
            "https://careers.jazzworld.com.pk/"
        ),
        make_company(
            "NETSOL Technologies", "Pakistan",
            "Data Analyst, Business Analyst",
            "https://www.netsoltech.com/",
            "https://careers.netsoltech.com/openings/"
        ),
        make_company(
            "Microsoft", "International",
            "Data Analyst, Business Analyst",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        ),
        make_company(
            "Amazon", "International",
            "Data Analyst, Business Intelligence",
            "https://www.amazon.com/",
            "https://www.amazon.jobs/"
        )
    ],

    "Data Scientist": [
        make_company(
            "Systems Limited", "Pakistan",
            "Data Scientist, Data Specialist",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "Jazz", "Pakistan",
            "Data Scientist, Data Analyst",
            "https://jazz.com.pk/",
            "https://careers.jazzworld.com.pk/"
        ),
        make_company(
            "IBM", "International",
            "Data Scientist, Research Scientist",
            "https://www.ibm.com/",
            "https://www.ibm.com/careers"
        ),
        make_company(
            "Google", "International",
            "Data Scientist, Data Analytics",
            "https://www.google.com/",
            "https://careers.google.com/"
        )
    ],

    "Database Administrator": [
        make_company(
            "Systems Limited", "Pakistan",
            "Database Administrator, SQL Developer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "Jazz", "Pakistan",
            "Database Specialist, Database Administrator",
            "https://jazz.com.pk/",
            "https://careers.jazzworld.com.pk/"
        ),
        make_company(
            "Oracle", "International",
            "Database Administrator, Database Engineer",
            "https://www.oracle.com/",
            "https://careers.oracle.com/"
        ),
        make_company(
            "Microsoft", "International",
            "Database Engineer, Database Administrator",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        )
    ],

    "Graphic Designer": [
        make_company(
            "Interwood", "Pakistan",
            "Graphic Designer, Visual Designer",
            "https://interwood.pk/",
            "https://interwood.pk/"
        ),
        make_company(
            "Ogilvy", "Pakistan / International",
            "Graphic Designer, Creative Designer",
            "https://www.ogilvy.com/",
            "https://www.ogilvy.com/careers"
        ),
        make_company(
            "Adobe", "International",
            "Graphic Designer, Visual Design Roles",
            "https://www.adobe.com/",
            "https://careers.adobe.com/"
        ),
        make_company(
            "Canva", "International",
            "Visual Designer, Graphic Designer",
            "https://www.canva.com/",
            "https://www.canva.com/careers/"
        )
    ],

    "UI UX Designer": [
        make_company(
            "10Pearls", "Pakistan / International",
            "UI Designer, UX Designer",
            "https://10pearls.com/",
            "https://10pearls.applytojob.com/"
        ),
        make_company(
            "Systems Limited", "Pakistan",
            "UI/UX Designer, Product Designer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "Adobe", "International",
            "UX Designer, Product Designer",
            "https://www.adobe.com/",
            "https://careers.adobe.com/"
        ),
        make_company(
            "Microsoft", "International",
            "UX Designer, Product Designer",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        )
    ],

    "Animator": [
        make_company(
            "Post Amazers", "Pakistan",
            "Animator, Motion Graphics Artist",
            "https://postamazers.com/",
            "https://postamazers.com/"
        ),
        make_company(
            "Mano Animation Studios", "Pakistan",
            "2D Animator, 3D Animator",
            "https://manoanimationstudios.com/",
            "https://manoanimationstudios.com/"
        ),
        make_company(
            "Pixar", "International",
            "Animator, Character Artist",
            "https://www.pixar.com/",
            "https://www.pixar.com/careers"
        ),
        make_company(
            "DreamWorks Animation", "International",
            "Animator, Story Artist",
            "https://www.dreamworks.com/",
            "https://www.dreamworks.com/careers"
        )
    ],

    "Game Developer": [
        make_company(
            "Mindstorm Studios", "Pakistan",
            "Game Developer, Game Designer",
            "https://mindstormstudios.com/",
            "https://mindstormstudios.com/"
        ),
        make_company(
            "WeRPlay", "Pakistan",
            "Game Developer, Game Artist",
            "https://werplay.com/",
            "https://werplay.com/"
        ),
        make_company(
            "Ubisoft", "International",
            "Game Programmer, Game Designer",
            "https://www.ubisoft.com/",
            "https://www.ubisoft.com/en-us/company/careers"
        ),
        make_company(
            "Electronic Arts", "International",
            "Game Developer, Game Designer",
            "https://www.ea.com/",
            "https://www.ea.com/careers"
        )
    ],

    "Cybersecurity Analyst": [
        make_company(
            "Systems Limited", "Pakistan",
            "Security Analyst, Cybersecurity Specialist",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "NETSOL Technologies", "Pakistan",
            "Information Security Specialist",
            "https://www.netsoltech.com/",
            "https://careers.netsoltech.com/openings/"
        ),
        make_company(
            "Cisco", "International",
            "Cybersecurity Analyst, Security Engineer",
            "https://www.cisco.com/",
            "https://jobs.cisco.com/"
        ),
        make_company(
            "IBM", "International",
            "Security Analyst, Cybersecurity Consultant",
            "https://www.ibm.com/",
            "https://www.ibm.com/careers"
        )
    ],

    "Network Engineer": [
        make_company(
            "PTCL", "Pakistan",
            "Network Engineer, Network Administrator",
            "https://ptcl.com.pk/",
            "https://ptcl.com.pk/"
        ),
        make_company(
            "Jazz", "Pakistan",
            "Network Engineer, Network Operations",
            "https://jazz.com.pk/",
            "https://careers.jazzworld.com.pk/"
        ),
        make_company(
            "Cisco", "International",
            "Network Engineer, Network Support Engineer",
            "https://www.cisco.com/",
            "https://jobs.cisco.com/"
        ),
        make_company(
            "Juniper Networks", "International",
            "Network Engineer, Network Specialist",
            "https://www.juniper.net/",
            "https://careers.juniper.net/"
        )
    ],

    "Cloud Engineer": [
        make_company(
            "Systems Limited", "Pakistan",
            "Cloud Engineer, DevOps Engineer",
            "https://www.systemsltd.com/",
            "https://www.systemsltd.com/careers/"
        ),
        make_company(
            "10Pearls", "Pakistan / International",
            "Cloud Engineer, DevOps Engineer",
            "https://10pearls.com/",
            "https://10pearls.applytojob.com/"
        ),
        make_company(
            "Amazon Web Services", "International",
            "Cloud Engineer, Cloud Support Associate",
            "https://aws.amazon.com/",
            "https://www.amazon.jobs/"
        ),
        make_company(
            "Microsoft", "International",
            "Azure Cloud Engineer, Cloud Architect",
            "https://www.microsoft.com/",
            "https://careers.microsoft.com/"
        )
    ],

    "Physics Researcher": [
        make_company(
            "National Centre for Physics", "Pakistan",
            "Research Assistant, Research Scientist",
            "https://www.ncp.edu.pk/",
            "https://www.ncp.edu.pk/"
        ),
        make_company(
            "PIEAS", "Pakistan",
            "Researcher, Scientific Research Roles",
            "https://www.pieas.edu.pk/",
            "https://www.pieas.edu.pk/"
        ),
        make_company(
            "CERN", "International",
            "Research Physicist, Research Fellow",
            "https://home.cern/",
            "https://careers.cern/"
        ),
        make_company(
            "NASA", "International",
            "Research Scientist, Physics Research Roles",
            "https://www.nasa.gov/",
            "https://www.nasa.gov/careers/"
        )
    ],

    "Mathematics Teacher": [
        make_company(
            "Beaconhouse", "Pakistan",
            "Mathematics Teacher, Subject Teacher",
            "https://www.beaconhouse.net/",
            "https://www.beaconhouse.net/"
        ),
        make_company(
            "The City School", "Pakistan",
            "Mathematics Teacher, Academic Staff",
            "https://thecityschool.edu.pk/",
            "https://thecityschool.edu.pk/"
        ),
        make_company(
            "Pearson", "International",
            "Mathematics Educator, Education Specialist",
            "https://www.pearson.com/",
            "https://www.pearson.com/careers.html"
        ),
        make_company(
            "Khan Academy", "International",
            "Math Content Specialist, Education Roles",
            "https://www.khanacademy.org/",
            "https://www.khanacademy.org/careers"
        )
    ],

    "Accountant": [
        make_company(
            "KPMG Pakistan", "Pakistan",
            "Accountant, Audit Associate",
            "https://kpmg.com/pk/en.html",
            "https://kpmg.com/pk/en/home/careers.html"
        ),
        make_company(
            "Deloitte Pakistan", "Pakistan",
            "Audit Associate, Finance Professional",
            "https://www.deloitte.com/",
            "https://www.deloitte.com/global/en/careers.html"
        ),
        make_company(
            "PwC", "International",
            "Accountant, Audit Associate",
            "https://www.pwc.com/",
            "https://www.pwc.com/gx/en/careers.html"
        ),
        make_company(
            "EY", "International",
            "Accountant, Financial Analyst",
            "https://www.ey.com/",
            "https://www.ey.com/en_gl/careers"
        )
    ],

    "Architect": [
        make_company(
            "Habib Fida Ali Architects", "Pakistan",
            "Architect, Architectural Designer",
            "https://www.hfa.com.pk/",
            "https://www.hfa.com.pk/"
        ),
        make_company(
            "Nayyar Ali Dada & Associates", "Pakistan",
            "Architect, Design Assistant",
            "https://www.nayyaralidada.com/",
            "https://www.nayyaralidada.com/"
        ),
        make_company(
            "Gensler", "International",
            "Architect, Design Professional",
            "https://www.gensler.com/",
            "https://www.gensler.com/careers"
        ),
        make_company(
            "Foster + Partners", "International",
            "Architect, Architectural Designer",
            "https://www.fosterandpartners.com/",
            "https://www.fosterandpartners.com/careers"
        )
    ],

    "Digital Marketing Specialist": [
        make_company(
            "Daraz", "Pakistan / International",
            "Digital Marketer, Marketing Specialist",
            "https://www.daraz.pk/",
            "https://www.daraz.com/careers/"
        ),
        make_company(
            "Zameen.com", "Pakistan",
            "Digital Marketing Executive, SEO Specialist",
            "https://www.zameen.com/",
            "https://www.zameen.com/"
        ),
        make_company(
            "Google", "International",
            "Digital Marketing Specialist, Marketing Analyst",
            "https://www.google.com/",
            "https://careers.google.com/"
        ),
        make_company(
            "HubSpot", "International",
            "Digital Marketer, Content Marketing Specialist",
            "https://www.hubspot.com/",
            "https://www.hubspot.com/careers"
        )
    ]
}


# Add company information to all career records
for career_name, company_list in companies_by_career.items():
    if career_name in career_data:
        career_data[career_name]["companies"] = company_list


# Career Matching Function
def recommend_career(interest, subject):

    scores = {}

    for career, details in career_data.items():

        score = 0

        if interest in details["interests"]:
            score += 2

        if subject in details["subjects"]:
            score += 1

        scores[career] = score

    best_career = max(scores, key=scores.get)
    best_score = scores[best_career]
    career_details = career_data[best_career]

    return best_career, best_score, career_details


# Top 3 Career Recommendation Function
def recommend_top_careers(interest, subject, limit=3):

    scores = {}

    for career, details in career_data.items():

        score = 0

        if interest in details["interests"]:
            score += 2

        if subject in details["subjects"]:
            score += 1

        scores[career] = score

    sorted_careers = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    top_careers = []

    for career, score in sorted_careers[:limit]:

        top_careers.append({
            "career": career,
            "score": score,
            "matching_percentage": round((score / 3) * 100),
            "career_details": career_data[career]
        })

    return top_careers


