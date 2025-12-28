-- Seed Data for News & Media Intelligence Platform
-- Initial reference data

-- Insert Categories
INSERT IGNORE INTO categories (name, description) VALUES
('Technology', 'Technology news, innovations, and tech industry updates'),
('Politics', 'Political news, government policies, and elections'),
('Environment', 'Environmental issues, climate change, and sustainability'),
('Finance', 'Financial news, markets, and economic updates'),
('Health', 'Health news, medical research, and wellness'),
('Sports', 'Sports news, matches, and athlete updates'),
('Entertainment', 'Entertainment news, movies, music, and celebrities'),
('Science', 'Scientific discoveries and research'),
('Education', 'Education news and academic updates'),
('Business', 'Business news and corporate updates'),
('Other', 'Other news categories');

-- Insert Common News Sources with Credibility Scores
INSERT IGNORE INTO sources (name, domain, credibility_score, description) VALUES
('Reuters', 'reuters.com', 95, 'International news agency'),
('Associated Press', 'apnews.com', 95, 'American news agency'),
('BBC News', 'bbc.com', 94, 'British public service broadcaster'),
('The New York Times', 'nytimes.com', 93, 'American daily newspaper'),
('The Guardian', 'theguardian.com', 92, 'British daily newspaper'),
('CNN', 'cnn.com', 90, 'American news channel'),
('The Washington Post', 'washingtonpost.com', 91, 'American daily newspaper'),
('Financial Times', 'ft.com', 92, 'British financial newspaper'),
('The Wall Street Journal', 'wsj.com', 91, 'American business-focused newspaper'),
('Bloomberg', 'bloomberg.com', 90, 'Financial news and data company'),
('NPR', 'npr.org', 89, 'American public radio network'),
('PBS News', 'pbs.org', 88, 'American public broadcasting service'),
('Al Jazeera', 'aljazeera.com', 87, 'Qatari news network'),
('The Economist', 'economist.com', 92, 'British weekly newspaper'),
('Time', 'time.com', 85, 'American news magazine');

