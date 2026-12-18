"""
Seed the accelerators table with the 9 curated startup accelerator/incubator
programs (Y Combinator, 500 Global, Antler, etc.) shown to users in the
"Accelerators" tab of the job portal.

Run once after the `accelerators` table has been created (api.py creates it
automatically on startup via initialize_db()):

    python seed_accelerators.py
"""
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

MYSQL_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME', 'job_portal'),
}

# (name, tier, cost_model, equity_taken, funding_amount, duration_weeks,
#  focus_stage, regions, india_access, institutional_tieups, key_features,
#  acceptance_rate, mentor_count, success_stories, website)
ACCELERATORS = [
    ('Y Combinator', 'TIER 1', 'Free (7% equity)', 7.0, 500000, 12,
     'Seed-stage', 'Global', 'YES', 'Sequoia, a16z, Accel, 500+ VCs',
     'Funding, credibility, demo day to 500+ investors', '1-2%', 500,
     'Airbnb, Dropbox, Stripe, Twitch', 'https://www.ycombinator.com'),

    ('500 Global', 'TIER 1', 'Free (6-7% equity)', 6.5, 125000, 12,
     'Early-stage', 'Asia, Southeast Asia, Global', 'YES',
     'Microsoft, Google, Asian VCs',
     'Seed funding, Asia-focused mentorship, demo day', '5-10%', 50,
     '1000+ startups invested', 'https://500.co'),

    ('Antler', 'TIER 1', 'Free (7-10% equity)', 8.5, 150000, 16,
     'Pre-seed to seed', 'Global (20+ hubs)', 'YES',
     'Global VC networks, investor introductions',
     'Co-founder matching, full-time residency, mentorship', '8-12%', 100,
     '300+ startups founded', 'https://www.antler.co'),

    ('Techstars', 'TIER 2', 'Free (6-10% equity)', 8.0, 125000, 12,
     'Early-stage', 'Global (select cities)', 'LIMITED',
     'Google, Amazon, corporate partners',
     'Mentor network, funding, investor intro', '3-5%', 100,
     '1000+ startups, $1B+ exits', 'https://www.techstars.com'),

    ('Entrepreneurs First', 'TIER 2', 'Selective (10% equity)', 10.0, 50000, 12,
     'Pre-idea', 'Europe, Singapore, selective', 'LIMITED',
     'VC networks, investor network',
     'Co-founder matching, pre-seed funding', '5-10%', 40,
     'Co-founder matching platform', 'https://www.entrepreneursfirst.co'),

    ('Founders Inc', 'TIER 2', 'Selective (varies)', 5.0, 50000, 24,
     'Early-stage', 'India', 'YES', 'Indian founders network, mentorship',
     'India-specific mentorship, founder community', '20-30%', 30,
     'India-focused startup support', 'https://foundersinc.io'),

    ('Z Fellows', 'TIER 2', 'Free', 0.0, 0, 8,
     'Early-stage', 'Selective', 'LIMITED', 'Founder network, mentorship',
     'Community, mentorship, learning programs', '15-25%', 20,
     'Community-driven support', 'https://www.zfellows.com'),

    ('South Park Commons', 'NOT RECOMMENDED', 'Paid ($3-5K/month)', 0.0, 0, 12,
     'Exploration', 'US-only (San Francisco)', 'NO', 'SV investor network',
     'Community, mentorship, networking events', '20-30%', 50,
     'SV-based founder community', 'https://www.southparkcommons.com'),

    ('On Deck', 'NOT RECOMMENDED', 'Paid ($5-15K)', 0.0, 0, 8,
     'Exploration', 'US-focused', 'LIMITED', 'VC networks',
     'Fellowship programs, cohort-based learning', '30-40%', 30,
     'Cohort-based learning', 'https://www.beondeck.com'),
]


def seed():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()

    for acc in ACCELERATORS:
        cursor.execute("""
            INSERT INTO accelerators
                (name, tier, cost_model, equity_taken, funding_amount, duration_weeks,
                 focus_stage, regions, india_access, institutional_tieups, key_features,
                 acceptance_rate, mentor_count, success_stories, website)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                tier = VALUES(tier),
                cost_model = VALUES(cost_model),
                equity_taken = VALUES(equity_taken),
                funding_amount = VALUES(funding_amount),
                duration_weeks = VALUES(duration_weeks),
                focus_stage = VALUES(focus_stage),
                regions = VALUES(regions),
                india_access = VALUES(india_access),
                institutional_tieups = VALUES(institutional_tieups),
                key_features = VALUES(key_features),
                acceptance_rate = VALUES(acceptance_rate),
                mentor_count = VALUES(mentor_count),
                success_stories = VALUES(success_stories),
                website = VALUES(website)
        """, acc)

    conn.commit()
    print(f"Seeded/updated {len(ACCELERATORS)} accelerators.")
    cursor.close()
    conn.close()


if __name__ == '__main__':
    seed()
