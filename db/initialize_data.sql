-- Sample data: 15 rows per table, every column filled in.
-- Names are fictional characters and emails use example.com.
-- Foreign keys are looked up by email and climb name, so this runs on an
-- empty database or one that already has rows.
USE climbing_club;

INSERT INTO Members
    (sjsu_id, discord_name, school_year, first_name, last_name, email, join_date)
VALUES
    ('100000001', 'strawhat_luffy', 'Freshman', 'Luffy', 'Monkey', 'luffy.monkey@example.com', '2025-08-25'),
    ('100000002', 'believe_it', 'Sophomore', 'Naruto', 'Uzumaki', 'naruto.uzumaki@example.com', '2025-08-27'),
    ('100000003', 'kakarot', 'Senior', 'Goku', 'Son', 'goku.son@example.com', '2025-09-02'),
    ('100000004', 'moon_prism', 'Junior', 'Usagi', 'Tsukino', 'usagi.tsukino@example.com', '2025-09-05'),
    ('100000005', 'see_you_space_cowboy', 'Graduate', 'Spike', 'Spiegel', 'spike.spiegel@example.com', '2025-09-10'),
    ('100000006', 'fullmetal', 'Junior', 'Edward', 'Elric', 'edward.elric@example.com', '2025-09-12'),
    ('100000007', 'deku', 'Freshman', 'Izuku', 'Midoriya', 'izuku.midoriya@example.com', '2025-09-18'),
    ('100000008', 'water_breathing', 'Sophomore', 'Tanjiro', 'Kamado', 'tanjiro.kamado@example.com', '2025-10-01'),
    ('100000009', 'eat_my_shorts', 'Freshman', 'Bart', 'Simpson', 'bart.simpson@example.com', '2025-10-08'),
    ('100000010', 'im_ready', 'Other', 'SpongeBob', 'SquarePants', 'spongebob.squarepants@example.com', '2025-10-15'),
    ('100000011', 'crystal_gem', 'Sophomore', 'Steven', 'Universe', 'steven.universe@example.com', '2026-01-26'),
    ('100000012', 'mathematical', 'Junior', 'Finn', 'Mertens', 'finn.mertens@example.com', '2026-02-02'),
    ('100000013', 'grappling_hook', 'Freshman', 'Mabel', 'Pines', 'mabel.pines@example.com', '2026-02-09'),
    ('100000014', 'hunter_gon', 'Senior', 'Gon', 'Freecss', 'gon.freecss@example.com', '2026-02-16'),
    ('100000015', 'waku_waku', 'Other', 'Anya', 'Forger', 'anya.forger@example.com', '2026-03-02');

INSERT INTO Events
    (event_name, event_date, location, description, Price, image_path)
VALUES
    ('Fall Kickoff Social', '2025-08-29 18:00', 'SJSU Student Union', 'Meet the officers and sign up for the club.', 0.00, 'images/placeholder-photo.svg'),
    ('Intro to Bouldering', '2025-09-06 17:00', 'Studio Climbing Gym', 'Beginner lesson on footwork and falling safely.', 5.00, 'images/placeholder-photo.svg'),
    ('Castle Rock Day Trip', '2025-09-20 08:00', 'Castle Rock State Park', 'Outdoor bouldering trip. Carpools leave from campus.', 9.99, 'images/placeholder-photo.svg'),
    ('Belay Certification Night', '2025-10-04 18:30', 'Planet Granite San Jose', 'Learn to belay and pass the gym belay test.', 7.50, 'images/placeholder-photo.svg'),
    ('Halloween Costume Climb', '2025-10-31 19:00', 'Studio Climbing Gym', 'Climb in costume. Prizes for the best one.', 0.00, 'images/placeholder-photo.svg'),
    ('Route Setting Workshop', '2025-11-08 16:00', 'Studio Climbing Gym', 'Routesetters show how a climb is planned and set.', 5.00, 'images/placeholder-photo.svg'),
    ('Friendsgiving Potluck', '2025-11-22 18:00', 'SJSU Student Union', 'Bring a dish and hang out after climbing.', 0.00, 'images/placeholder-photo.svg'),
    ('Finals Destress Session', '2025-12-10 19:00', 'Studio Climbing Gym', 'Low-key climbing to take a break from studying.', 0.00, 'images/placeholder-photo.svg'),
    ('Spring Kickoff Social', '2026-01-30 18:00', 'SJSU Student Union', 'Welcome back event for new and returning members.', 0.00, 'images/placeholder-photo.svg'),
    ('Technique Clinic', '2026-02-14 17:00', 'Planet Granite San Jose', 'Coaching on heel hooks, drop knees and flagging.', 6.00, 'images/placeholder-photo.svg'),
    ('Mortar Rock Trip', '2026-03-07 09:00', 'Mortar Rock Park, Berkeley', 'Outdoor climbing trip in the Berkeley hills.', 9.99, 'images/placeholder-photo.svg'),
    ('Club Bouldering Comp', '2026-04-11 12:00', 'Studio Climbing Gym', 'Friendly competition with divisions for every level.', 8.00, 'images/placeholder-photo.svg'),
    ('End of Year Banquet', '2026-05-08 18:00', 'SJSU Student Union', 'Celebrate the year and announce next year''s officers.', 0.00, 'images/placeholder-photo.svg'),
    ('Fall Welcome Climb', '2026-08-28 18:00', 'Studio Climbing Gym', 'First climb of the semester. Shoes provided.', 0.00, 'images/placeholder-photo.svg'),
    ('Winter Break Send Off', '2027-01-15 17:00', 'Planet Granite San Jose', 'One last session before winter break ends.', 4.00, 'images/placeholder-photo.svg');

INSERT INTO Officers (member_id, position, image_path)
VALUES
    ((SELECT member_id FROM Members WHERE email = 'goku.son@example.com'), 'President', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'usagi.tsukino@example.com'), 'Vice President', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'spike.spiegel@example.com'), 'Treasurer', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'edward.elric@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'tanjiro.kamado@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'gon.freecss@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'finn.mertens@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'naruto.uzumaki@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'izuku.midoriya@example.com'), 'Events Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'mabel.pines@example.com'), 'Marketing Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'anya.forger@example.com'), 'Marketing Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'steven.universe@example.com'), 'Marketing Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'spongebob.squarepants@example.com'), 'Marketing Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'bart.simpson@example.com'), 'Marketing Team', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'luffy.monkey@example.com'), 'Marketing Team', 'images/placeholder-photo.svg');

INSERT INTO Routesetters (member_id, routesetting_name, image_path)
VALUES
    ((SELECT member_id FROM Members WHERE email = 'luffy.monkey@example.com'), 'Gum Gum Setter', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'naruto.uzumaki@example.com'), 'Shadow Clone Setter', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'goku.son@example.com'), 'Super Saiyan Sets', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'usagi.tsukino@example.com'), 'Moon Crux', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'spike.spiegel@example.com'), 'Bebop Boulders', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'edward.elric@example.com'), 'Equivalent Exchange', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'izuku.midoriya@example.com'), 'One For All Problems', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'tanjiro.kamado@example.com'), 'Hinokami Holds', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'bart.simpson@example.com'), 'El Barto', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'spongebob.squarepants@example.com'), 'Krusty Crimps', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'steven.universe@example.com'), 'Gem Problems', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'finn.mertens@example.com'), 'Algebraic Arete', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'mabel.pines@example.com'), 'Sweater Sends', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'gon.freecss@example.com'), 'Nen Lines', 'images/placeholder-photo.svg'),
    ((SELECT member_id FROM Members WHERE email = 'anya.forger@example.com'), 'Peanut Problems', 'images/placeholder-photo.svg');

-- Climbs with an end date in the past have been taken down; the rest are on the wall.
INSERT INTO Climbs (name, grade, begin_date, end_date, x_position, y_position, color)
VALUES
    ('Pikachu', 'V1', '2026-11-02', '2027-02-01', 12.50, 28.00, '#f2d230'),
    ('Bulbasaur', 'V0', '2026-11-02', '2027-02-01', 20.00, 55.00, '#3cbe55'),
    ('Squirtle', 'V2', '2026-11-02', '2027-02-01', 27.50, 70.00, '#3b6fe0'),
    ('Jigglypuff', 'V3', '2026-11-09', '2027-02-08', 38.00, 22.00, '#e86ab0'),
    ('Snorlax', 'V5', '2026-11-09', '2027-02-08', 45.00, 62.00, '#161616'),
    ('Gengar', 'V6', '2026-11-09', '2027-02-08', 55.00, 30.00, '#7a3ec8'),
    ('Eevee', 'V2', '2026-11-16', '2027-02-15', 62.00, 50.00, '#f7f7f7'),
    ('Psyduck', 'V1', '2026-11-16', '2027-02-15', 68.00, 72.00, '#f2d230'),
    ('Mewtwo', 'V9', '2026-11-16', '2027-02-15', 75.00, 25.00, '#7a3ec8'),
    ('Lucario', 'V7', '2026-11-23', '2027-02-22', 82.00, 45.00, '#3b6fe0'),
    ('Gyarados', 'V8', '2026-11-23', '2027-02-22', 88.00, 65.00, '#e23b3b'),
    ('Machamp', 'V4', '2026-11-23', '2027-02-22', 35.00, 45.00, '#e23b3b'),
    ('Onix', 'V3', '2026-09-07', '2026-10-26', 15.00, 40.00, '#161616'),
    ('Dragonite', 'V10', '2026-09-07', '2026-10-26', 50.00, 75.00, '#f2d230'),
    ('Magikarp', 'V0', '2026-09-14', '2026-11-02', 70.00, 38.00, '#e23b3b');

INSERT INTO RoutesetterSetsClimb (routesetter_id, climb_id)
VALUES
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Gum Gum Setter'), (SELECT climb_id FROM Climbs WHERE name = 'Pikachu')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Shadow Clone Setter'), (SELECT climb_id FROM Climbs WHERE name = 'Bulbasaur')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Super Saiyan Sets'), (SELECT climb_id FROM Climbs WHERE name = 'Squirtle')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Moon Crux'), (SELECT climb_id FROM Climbs WHERE name = 'Jigglypuff')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Bebop Boulders'), (SELECT climb_id FROM Climbs WHERE name = 'Snorlax')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Equivalent Exchange'), (SELECT climb_id FROM Climbs WHERE name = 'Gengar')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'One For All Problems'), (SELECT climb_id FROM Climbs WHERE name = 'Eevee')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Hinokami Holds'), (SELECT climb_id FROM Climbs WHERE name = 'Psyduck')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'El Barto'), (SELECT climb_id FROM Climbs WHERE name = 'Mewtwo')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Krusty Crimps'), (SELECT climb_id FROM Climbs WHERE name = 'Lucario')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Gem Problems'), (SELECT climb_id FROM Climbs WHERE name = 'Gyarados')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Algebraic Arete'), (SELECT climb_id FROM Climbs WHERE name = 'Machamp')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Sweater Sends'), (SELECT climb_id FROM Climbs WHERE name = 'Onix')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Nen Lines'), (SELECT climb_id FROM Climbs WHERE name = 'Dragonite')),
    ((SELECT routesetter_id FROM Routesetters WHERE routesetting_name = 'Peanut Problems'), (SELECT climb_id FROM Climbs WHERE name = 'Magikarp'));

INSERT INTO Ascents (member_id, climb_id, ascent_date, ascent_grade)
VALUES
    ((SELECT member_id FROM Members WHERE email = 'luffy.monkey@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Pikachu'), '2026-11-03', 'V1'),
    ((SELECT member_id FROM Members WHERE email = 'naruto.uzumaki@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Pikachu'), '2026-11-05', 'V2'),
    ((SELECT member_id FROM Members WHERE email = 'goku.son@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Mewtwo'), '2026-11-20', 'V9'),
    ((SELECT member_id FROM Members WHERE email = 'usagi.tsukino@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Bulbasaur'), '2026-11-04', 'V0'),
    ((SELECT member_id FROM Members WHERE email = 'spike.spiegel@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Snorlax'), '2026-11-12', 'V5'),
    ((SELECT member_id FROM Members WHERE email = 'edward.elric@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Gengar'), '2026-11-14', 'V6'),
    ((SELECT member_id FROM Members WHERE email = 'izuku.midoriya@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Squirtle'), '2026-11-06', 'V3'),
    ((SELECT member_id FROM Members WHERE email = 'tanjiro.kamado@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Jigglypuff'), '2026-11-10', 'V3'),
    ((SELECT member_id FROM Members WHERE email = 'bart.simpson@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Psyduck'), '2026-11-18', 'V1'),
    ((SELECT member_id FROM Members WHERE email = 'spongebob.squarepants@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Eevee'), '2026-11-17', 'V2'),
    ((SELECT member_id FROM Members WHERE email = 'steven.universe@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Machamp'), '2026-11-25', 'V4'),
    ((SELECT member_id FROM Members WHERE email = 'finn.mertens@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Lucario'), '2026-11-27', 'V7'),
    ((SELECT member_id FROM Members WHERE email = 'mabel.pines@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Magikarp'), '2026-09-20', 'V0'),
    ((SELECT member_id FROM Members WHERE email = 'gon.freecss@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Dragonite'), '2026-10-10', 'V10'),
    ((SELECT member_id FROM Members WHERE email = 'anya.forger@example.com'), (SELECT climb_id FROM Climbs WHERE name = 'Onix'), '2026-09-15', 'V2');
