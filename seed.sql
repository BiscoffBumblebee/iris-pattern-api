-- Iris Pattern API — seed data.
--
-- Real patterns drawn from three established frameworks, reframed for a
-- non-romantic friendship context, each with a non-verdict reflection.
-- Tone is trauma-informed and non-alarming: these describe, they do not
-- diagnose, and none delivers a verdict about any particular relationship.
--
-- Sources (see README):
--   * Power & Control Wheel — Domestic Abuse Intervention Programs (Duluth Model)
--   * Coercive control — Evan Stark, "Coercive Control" (2007)
--   * FOG — Susan Forward, "Emotional Blackmail" (1997)
--
-- Idempotent: ON CONFLICT clauses let this be re-run without duplicating rows.
-- No user content appears here — only public educational material (ADR-0001).

INSERT INTO frameworks (key, name, description) VALUES
(
    'power_control_wheel',
    'Power & Control Wheel',
    'A map of the tactics used to gain and keep power over another person, developed by the Domestic Abuse Intervention Programs (the "Duluth Model"). Originally drawn for intimate relationships, its tactics — isolation, blame-shifting, put-downs — also describe how control can show up between friends.'
),
(
    'coercive_control',
    'Coercive Control',
    'A pattern, described by Evan Stark, in which one person steadily constrains another''s freedom through monitoring, rules, and small daily demands rather than through any single dramatic event. The harm is cumulative: it is the ongoing restriction of your autonomy, not one argument.'
),
(
    'fog',
    'FOG — Fear, Obligation, Guilt',
    'A term from Susan Forward''s work on emotional blackmail for the three feelings often used to pressure someone into compliance: Fear of their reaction, a sense of Obligation you can never discharge, and Guilt that arrives whenever you put yourself first.'
)
ON CONFLICT (key) DO NOTHING;

INSERT INTO patterns (framework_id, name, description, reflection, is_published) VALUES
(
    (SELECT id FROM frameworks WHERE key = 'power_control_wheel'),
    'Narrowing your world',
    'A friend who, little by little, discourages your other friendships — pointing out flaws in the people you''re close to, needing your time whenever you''d see others, or making you feel that no one else really understands you. Over time your world gets smaller and more centred on them.',
    'You might notice how you feel after seeing other friends, and whether spending time with them has quietly become something you explain or apologise for.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'power_control_wheel'),
    'It always comes back to you',
    'When something hurts you and you raise it, the conversation reliably turns around: you''re told you''re too sensitive, that it didn''t happen the way you remember, or that you''re the one who really caused it. The original hurt dissolves and you end up reassuring them.',
    'You might consider whether, after these conversations, you more often come away with an apology or with the sense that you owe one.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'power_control_wheel'),
    'Jokes at your expense',
    'Comments that put you down, delivered as teasing — about your appearance, your choices, your intelligence — usually in front of others, and followed by "I''m only joking, you know I love you" if you don''t laugh along.',
    'You might reflect on whether the jokes tend to land on the same tender spots, and how it feels to be the one always asked to take it lightly.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'coercive_control'),
    'Always needing to know',
    'A friend who expects to know where you are, who you''re with, and why you didn''t reply sooner — framed as closeness or worry, but experienced as being kept track of. Being out of contact for a while comes with a cost when you return.',
    'You might notice whether you find yourself pre-composing explanations for ordinary time apart, before you''ve even been asked.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'coercive_control'),
    'The rules keep multiplying',
    'Small expectations about how you should behave toward them — how fast to reply, how to word things, what you''re allowed to do without checking first — that quietly accumulate. Each one seems minor, but together they shrink the space in which you can just be yourself.',
    'You might consider how many small rules you''re currently keeping track of to keep the peace, and whether the list has been growing.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'fog'),
    'Walking on eggshells',
    'You find yourself managing your words and actions around a friend to avoid setting off their anger, sulking, or withdrawal. A lot of your energy goes into predicting and preventing their reaction rather than simply being with them.',
    'You might reflect on how much of your attention, before and during time together, goes to anticipating how they''ll react.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'fog'),
    'You owe them',
    'A friend keeps a running account of what they''ve done for you, brought up whenever you hesitate to do what they want. Past kindness becomes a debt that can never quite be paid off, and saying no feels like ingratitude.',
    'You might notice whether support between you flows both ways freely, or whether one person''s past help is used to settle present disagreements.',
    TRUE
),
(
    (SELECT id FROM frameworks WHERE key = 'fog'),
    'Guilt whenever you say no',
    'Declining an invitation, setting a limit, or simply being unavailable is met with hurt, cold silence, or a reminder of how much they''re struggling — so that choosing for yourself reliably leaves you feeling guilty, and you often give in to make the feeling stop.',
    'You might consider what tends to happen, and how you''re made to feel, in the hours after you say no to this person.',
    TRUE
)
ON CONFLICT (framework_id, name) DO NOTHING;
