"""Helps its owner in a sales call. The small app Jarvis Calls hears what the program of the call plays and gives only words, see Far. When it may not, and the notetaker of Wispr Flow runs, that app writes down on this Mac who says what, and this reads along.
Nothing of a call is written to a file. What goes to Claude while it is on stands in live.py. What to answer to "too expensive" and the like stands in this file, so it is on the screen in the moment it is needed."""
import collections, difflib, glob, json, os, re, threading, time

MEETINGS = os.path.expanduser('~/Library/Application Support/Wispr Flow/meetings/')
_MY = r"(?:my|our|the)"
_SO = r"(?:(?:a|way|very|too|really|quite|so|bit|little|just|also|pretty|still|slightly|on|the|side|kind|of) ){0,5}"
_PRICE = r"(?:price|pricing|prices|rates?|costs?|quote|quotation|offer|amount|charges|fees?|package)"
_WHO = r"(?:boss|partners?|wife|husband|father|dad|brother|mother|family|team|manager|directors?|md|ceo|owner|management|co-?founders?|founders?|board|marketing (?:team|head|manager)|head|seniors?)"

_END = r"(?=[.,?!]|$)"     # nothing more comes in this thought. Behind a sentence that still grows stands a …, so such a point waits for the next word
_GO = rf"(?:start|begin)(?: (?:from|on|this|next week|immediately|right away|soon|work|after (?:that|this)|the (?:work|project|shoot))\b| with (?:\w+ ){{1,3}}(?:reels?|videos?|films?|package|shoot|project)\b|{_END})"
_ASK = r"(?<!\byou can )(?<!\bplease )\b(?:ask|check with|talk to|speak (?:to|with)|consult(?: with)?|convince|discuss (?:it |this |that )?with|confirm with)"
_NOT = r"(?<!\ban )(?<!\bnot )(?<!\bnot so )(?<!\bnot that )(?<!\bnot too )(?<!\bnot very )(?<!\blook )(?<!\blooks )"     # "an expensive camera", "not so expensive"

# What the other side says, how that is called on the card, and what to do about it. The first one that fits counts. Every point has to be read in a second, while somebody is waiting for an answer.
TACTICS = {
    'ready': (rf"\b(?:when|how soon|how|where) (?:can|do|shall|should|will|could) (?:we|you|i) (?:{_GO}|proceed|go ahead|book{_END}|pay|sign)\b|\bwhat(?:'s| is| are) the next steps?\b|\b(?:let(?:'?s| us)|we can|can we|shall we|we want to|i want to|(?:we|i)(?:'re|'m| are| am) ready to) (?:do it(?: then)?{_END}|{_GO}|go ahead|proceed|sign)\b|\bcan you {_GO}|\bgo with you{_END}|\b(?:send|share)(?: (?:me|us))? (?:the |your )?(?:invoice|contract|agreement|bank details|payment (?:link|details))\b", 'They are ready. Stop selling',
              'Say: “Great. Shall we start on Monday?”', 'Fix three things: the date, the first payment, who answers for them'),
    'others': (r"\b(?:another|other|different|existing|current|cheaper) (?:agency|agencies|vendors?|studios?|freelancers?|production house|quotes?|editors?)\b|(?<!\bthe )(?<!\bour )\b(?:another|other|different) compan(?:y|ies)\b|\balready (?:working with|work with|tied up|signed)\b|\balready (?:\w+ ){0,3}(?:agency|agencies|vendor|freelancer|editor|videographer)\b|\balready have (?:someone|somebody|a (?:team|guy|person))\b|\bhave (?:our|my) own (?:team|editor|guy|people|videographer|person)\b|(?<!\byou a )\bfreelancers?\b|\bin ?-?house (?:team|editor|guy|person)\b|\b(?:someone|somebody) else (?:is (?:doing|giving|making|offering|charging)|does|for|who)\b|\bothers (?:are )?(?:charg|giv|offer|quot)\w*|\bmy (?:nephew|cousin|friend|brother|son|daughter)\b[^.?!]{0,12} (?:edits?|shoots?|makes? (?:videos?|reels?)|does (?:it|this|videos?|reels?))\b|\bwhy should (?:we|i) (?:choose|pick|hire|take|go with) you\b|\bwhat makes you (?:different|better|special)\b|\bhow are you (?:different|better)\b|\bcomparing\b|\bcheaper (?:elsewhere|somewhere|option|than you)\b", 'They look at somebody else',
               'Never talk badly about them', 'Ask: “What do you like there? What is missing?”', 'Show the film of yours that is closest to their work', 'Offer one test video, then they compare'),
    'discount': (rf"(?<!\bour )\bdiscounts?\b|(?<!\bour )\b(?:best|final|last) (?:price|rate|offer)\b|\bnegotia(?:ble|te|tion)\b|\b(?:lower|reduce|decrease|cut|bring down|adjust|match) (?:the |your |this |that |their )?{_PRICE}\b|\b(?:best|lowest|least|minimum) (?:that )?you can (?:do|go|give|offer)\b|\bround (?:it |this )?(?:off|down)\b|\b(?:reduce|lower|bring) it (?:down|to|a (?:bit|little))\b|\b(?:anything|something) (?:about|on) (?:the |your )?{_PRICE}\b|\byou (?:do|make|give|offer)\b[^.?!]{{0,25}} (?:cheaper|for free|better (?:price|rate|deal|offer)|(?:for|in|at) (?:rs\.? ?|₹ ?)?[\w,.]+(?: \w+)? ?(?:k|thousand|lakhs?|rupees))\b|\b{_PRICE} (?:down|lower|kam|kadime)\b|\b(?:do|make) it (?:for|in) less\b|\bcome down(?: (?:a (?:bit|little)|little|more|further|on (?:the|your) {_PRICE}|to (?:rs\.? ?|₹ ?)?(?:\d[\d,]{{3,}}|[\w,.]+(?: \w+)? ?(?:k|thousand|lakhs?|rupees)))\b|{_END})|\b(?:kam|kadime) (?:kar|maa?d|ho sak|ho jaa?y|nah?in? ho|aagutt)\w*", 'They want it cheaper',
                 'Never just cut. Trade', 'Say: “I can do that if we take one video out.”', 'Then stay quiet and let them answer'),
    'price': (rf"{_NOT}\b(?:expensive|costly|pricey|overpriced|m[ae]h[ae]?ng[aei]|dubaari)\b|(?<!\bour )\b(?:{_PRICE}|\d ?k|thousand|lakhs?|rupees)(?:'s| is| are| was| seems?| looks?| feels?| sounds?)? {_SO}(?:higher|high|much|big|steep)\b|\bon the higher side\b|(?:\b(?:is|was|that'?s|it'?s|sounds like|seems)(?: \w+)? a lot of money\b)|(?:^|[.?!] )(?:(?:oh|no|hmm?|hum|okay|sorry|sir|way|far|a bit|little|still)\b[, ]*)*too (?:much|high)(?= ?(?:[.?!,]|$|for (?:us|me)\b|sir\b|man\b|bro\b))|\b(?:it|that|this)(?:'s| is| was) {_SO}(?:too (?:much|high)\b(?! (?:work|time|effort|detail|information|trouble)\b|…)|high(?= for\b|[.,?!]|$)|(?:lot|big amount|huge amount)(?= of money| for\b|[.,?!]|$))|\bso much for (?:one|a|this|just)\b|\bexpect\w*\b[^.?!]{{0,20}} (?:so|that|this) much\b|\b(?:more than|above) (?:what )?(?:we|i) (?:had |have )?(?:planned|thought|expected|in mind)\b|\bover budget\b|\ba bit much\b|\btoo steep\b|\b(?:out of|over|above|beyond|not in|not within) {_MY} budget\b|\b(?:can'?t|cannot|can not|couldn'?t) (?:afford|(?:spend|pay|give) (?:that|this|so) much)\b"
              r"|\b(?:no|not|don'?t have|do not have|limited|tight|less|small|low) (?:(?:that|the|a|enough|so|this|much|any|kind|of) ){0,4}(?:budget|money|funds)\b|\b(?:budget|money|funds) (?:is|are|was) (?:(?:very|too|a|bit|little|quite|really|so) ){0,3}(?:low|less|tight|small|limited|not (?:that|so) (?:much|big|high))\b|\b(?:zyada|jaa?sti) (?:hai|ho gay|ho rah|lag|ide|aa[yg])\w*", 'They said: too expensive',
              'Stay calm. No discount yet', 'Say: “I hear you. Too much compared to what?”', 'Ask: “What is one new client worth to you?”', 'Then offer less for less | never the same for less'),
    'charge': (rf"\bhow much (?:do (?:you|we|i) (?:charge|take|ask|want|have to|need to)|does (?:it|this|that|the|one|an?)|will|would|is|are|for|it)\b|\bwhat(?:'s| is| are| will be| would be) (?:the |your )?(?:(?:total|final|approximate|rough|exact) )?{_PRICE}\b|\bwhat (?:do|does|did|will|would)\b[^.?!]{{0,25}} (?:cost|charge)\b|\bhow do you (?:charge|price|bill)\b|\bwhat (?:packages?|plans?|rates?) (?:do|are)\b|\b(?:tell|give)(?: (?:me|us))? (?:(?:the|your|an?|rough|approximate|ballpark|total|exact) ){{0,3}}(?:{_PRICE}|estimate|figure)\b|\bkitna (?:hai|hoga|lagega|charge|paisa)\b|\beshtu (?:aagut\w+|charge|ide|duddu)\b|\b(?:kitna|eshtu){_END}|\bkitne (?:ka|mein|me)\b|\b(?:price|rate|cost|charges?|bele) (?:kya|kitna|eshtu|enu|yenu)\b", 'They ask for the price',
               'First ask: “What should the film do for you?”', 'Then one number, calm | no “just”, no “only”', 'Say what is in it, then stop talking'),
    'decides': (rf"(?:{_ASK}|\b(?:run (?:it|this) by|show (?:it|this) to)) {_MY} {_WHO}\b|\bnot (?:my|the only one) (?:decision|call|who decides)\b|\bnot the decision ?-?maker\b|\b(?:can'?t|cannot|can not) decide (?:(?:this|it|that|anything) )?(?:alone|(?:by )?myself|on my own)\b|\b(?:have|need) to (?:ask|check with|talk to) (?:him|her|them)\b|\bdecision (?:is|lies) with\b|\b(?:discuss|check|talk|decide) (?:it |this |that )?internally\b|\b{_WHO} (?:has|have|needs?|will have) to (?:decide|approve|see|agree)\b|\b{_WHO} (?:will )?(?:decides?|approves?|takes? (?:(?:the|all|these|such|final) ){{1,2}}(?:calls?|decisions?))\b|\bneeds? (?:an )?approval\b", 'Somebody else decides',
                'Say: “Makes sense. What will they ask first?”', 'Offer a short call with both of them', 'Give them three points to take along'),
    'think': (r"(?<!\byou )(?<!\bwere )\b(?:think|thinking) (?:about|over|on) (?:it|this|that)\b|\b(?:let (?:me|us)|(?:need|have|want) to|will|we'll|i'll) think(?= (?:over|it|and)\b|[.?!]|$)|\b(?:get|call you) back(?= to you\b| (?:by|on|tomorrow)\b|[.,?!]|$)|\b(?:will|'ll|and) revert\b|\blet you know\b(?! (?:the|which|where|our|my)\b|…)|(?<!\bpeople )(?<!\bthey )\b(?:need|give (?:me|us)) (?:some|a little|little|more|a few) (?:time|days)\b|\bgive (?:me|us) (?:two|three|a couple of|\d) days\b|\bsleep on it\b|\bsome thought\b|\b(?:we'll|we will) see(?=[.?!]|$)|\bnot (?:so |very |really |100 percent )?(?:sure|convinced)\b(?! (?:if|whether)(?: (?:you|my)\b|…)|…)", 'They want to think about it',
              'Say: “Sure. What exactly do you want to think about?”', 'Price, trust or timing? | solve that one now', 'Fix the next call: a day and a time'),
    'later': (r"\bnot (?:right )?now\b|\bnot at the moment\b|\bnot the right time\b|\bon hold\b|\bnext (?:month|quarter|year) maybe\b|\b(?:let'?s|let us|maybe|may be|can we|could we|(?<!\byou can )call (?:me|us)|(?:we can|we'll|we will|i'll|i will) (?:do|start|talk|decide|see|think|plan|look|discuss|connect|speak|call|come back))\b[^.?!]{0,30}\b(?:later(?! today)|next (?:month|quarter|year)|after (?:the )?(?:diwali|pongal|sankranti|ugadi|holi|new year|festival|season|launch))\b|\b(?:i|we)(?:'m|'re| am| are) (?:\w+ ){1,2}busy\b|\blet(?:'?s| us) wait\b|\bcome back to (?:this|it|that)\b", 'They say: not now',
              'Say: “Fair. What will be different then?”', 'Ask what waiting costs them every month', 'Offer something small now: one video'),
    'trust': (r"(?<!\bwe )\bguarantee\w*\b|\bhow (?:do|can|will) (?:i|we) (?:know|trust|be sure)\b|\bwhat (?:if|happens if) (?:nobody|no one|(?:it|this|that|the|we|i|people)\b[^.?!]{0,30}(?:\bnot\b|n'?t\b|\bfails?\b))|\b(?:any|do you have|show (?:me|us)|some) (?:proof|results?|references?|case stud(?:y|ies)|testimonials?|examples?)\b|\brisky?\b|\bbad experience\b|\b(?:burn\w*|wasted|lost) (?:\w+ )?money\b|\b(?:will|does|did|do|can) (?:it|this|these|reels|videos) (?:really |actually |even )?(?:work|help|bring)\b|\b(?:don'?t|do not) think (?:it|this|that|reels|videos)(?:'ll| will| would)? (?:works?|helps?)\b|\bhave you (?:ever )?(?:worked (?:with|for|in|on)|(?:done|made|shot|handled) (?:any|something|this (?:kind|type)|such|similar|videos?|reels?|films?|ads?))\b|\b(?:last|previous|earlier) (?:agency|guy|vendor|studio|editor|person)\b|\b(?:we|i)(?:'ve| have)? (?:already |also )?tried (?:this|that|it|reels?|videos?|ads?|instagram|marketing|everything)\b|\bhow many (?:leads|clients|customers|views|followers|enquiries|sales)\b|\bwhat (?:results?|returns?)\b|\broi\b|\bis (?:it|this) (?:really )?worth\b|\bsee (?:\w+ ){0,3}your (?:\w+ )?(?:work|reels?|videos?|films?|portfolio)\b", 'They are not sure it works',
              'Tell one true story: before, after, one number', 'Say: “Let us start with one video. Then you decide.”', 'Promise only what you can keep'),
    'send': (r"(?<!\bwill )(?<!'ll )(?<!\bwe )(?<!\bi )\b(?:send|share|mail|email|e-mail|whatsapp|forward)(?: (?:me|us|it|over|across)){0,2} (?:(?:the|your|some|all|a|an|more|that|those|on|few|of) ){0,3}(?:(?<=your )(?:work|reels|videos|films)|(?<=on )whatsapp|(?<=an )e-?mail|(?<=a )(?:mail|message)|details?|proposal|quote|quotation|pdf|deck|portfolio|information|info|brochure|profile|samples?|presentation|everything|rate card|price list|links?)\b|\bin writing\b|\bdo you have (?:an?|any|some) (?:brochure|portfolio|deck|pdf|rate card|presentation|profile)\b", 'They want it in writing',
             'Say: “Gladly. What must be in it so that you can decide?”', 'Fix the next call before you hang up', 'Send it today: one page, one price'),
    'no need': (r"\bnot interested\b|\b(?:don'?t|do not) (?:really )?(?:need|require) (?:it|this|that|(?:any (?:more )?|an? )?(?:videos?|reels?|films?|ads?|agency|marketing)|any(?:thing| of (?:it|this|that))|more|your)\b|\bno need(?: (?:for|of) (?:it|this|that|any|videos?|reels?|marketing)\b| (?:right )?now\b|[.,?!]|$)|\bwe(?:'re| are) (?:fine|happy|okay|good) (?:as (?:we are|it is|of now)|for now|with (?:what|how|our))\b|\b(?:do|doing|make|making|manage|managing|handle|handling)\b(?: \w+){0,3} (?:ourselves|on our own|myself)\b|(?<!n't )(?<!\bnot )\b(?:get|getting|have) (?:enough|plenty of) (?:clients|customers|business|work|orders|leads)\b|\bdon'?t (?:do|believe in) (?:\w+ )?(?:marketing|ads|advertising|social media|videos|reels)\b|\b(?:customers|clients|buyers) are not on\b|\b(?:is|are) enough for (?:us|me)\b|\bdon'?t see (?:the|any) (?:point|need|use|benefit)\b", 'They see no need',
                'Ask: “How do new clients find you today?”', 'Ask: “Are you happy with how many come?”', 'Still no? Thank them and leave the door open'),
}
# The same in Kannada and Hindi, the way ears for English write it down
ALSO = {'price': r"|\b(?:bele|rate|price|duddu) (?:tumba |bahala |swalpa |bahut |thoda )?(?:jaa?sti|hecch[ua]|zyada)\b|\b(?:budget|paisa|duddu) (?:\w+ )?(?:nah?in?|illa|se bahar|ke bahar)\b", 'think': r"|\byoch\w*|\bsoch(?:na|ta|ti|te|enge|unga|ungi| ke| kar| lete?| lenge)\b|\b(?:thoda|swalpa) time (?:chahiye|beku|do|dijiye|kodi)\b",
        'decides': r"|\b(?:partner|palu ?dar\w*|boss|manager|appa|amma|papa|mummy|husband|wife|yajaman\w*)\b(?: \w+){0,2} (?:kel|puch|pooch|baat kar|maa?th?aa?d)\w*", 'ready': r"|\b(?:kab(?: se)?|chalo|yavaga) start\b|\bstart (?:karte|karenge|maa?dona)\b",
        'others': r"|\b(?:dusr[aei]|doosr[aei]|bere) (?:agency|studio|company|kade)\b", 'later': r"|\babhi nah?in?\b|\bbaad (?:mein|me|main)\b|\bke baad (?:dekh|kar|baat)\w*|\b(?:amele|aamele|mele|tingalu) (?:nod|maa?d|maa?th?aa?d)\w*|\beega beda\b",
        'trust': r"|\bkaam kar(?:ega|enge)\b|\bwork aag\w*|\b(?:proof|fayda|result) (?:hai|hoga|milega|ide|sigutt\w*|aagutt\w*)\b", 'send': r"|\bbhej (?:do|dijiye|dena)\b|\bbhejiye\b|\bwhatsapp (?:maa?di|kar\w*)\b|\bkal[iu]?si(?:kodi|ri)?\b",
        'no need': r"|\b(?:z|j)ar(?:oo|u)rat nah?in?\b|\binterest (?:illa|nah?in?)\b|(?:^|[.,?!] ?|\b(?:namge|namage|nanage|nange|idu|reels?|videos?) )beda\b"}
TACTICS = {k: (re.compile(v[0] + ALSO.get(k, ''), re.I), v[1], v[2:]) for k, v in TACTICS.items()}
# Words before such a point that make it one about their own business: "our products are expensive", "we give a discount"
OWN = re.compile(r"(?:\b(?:we|i) (?:\w+ )?(?:sell|give|offer|provide)|\bour (?:own )?(?:products?|customers?|clients?|guests?|patients?|students?|competitors?))\b(?:(?!\byou)[^.,?!]){0,40}$|\bour (?!budget)\w+ (?:is|are) (?:\w+ )?$", re.I)

_UNIT = r"(?:k|l|lakhs?|lacs?|crores?|cr|thousand|hazaa?r|saa?vira|laksha)"
_MONEY = r"(?:rupees|rs|inr|dollars|bucks)"
_PER = r"(?: (?:per|an?|each|every|for (?:one|an?|each|every)) (?:month|week|year|video|reel|film|ad|shoot|day))?"
_COUNTED = r"(?! ?%| on (?:instagram|youtube|facebook)| (?:(?!(?:per|an?|each|every|for|in|to|and|or)\b)\w+ )?(?:followers?|views?|subscribers?|people|persons?|likes?|users?|customers?|clients?|visitors?|members?|impressions?|times|percent|km|kilometers?|copies|units?|pieces|products?|orders?|employees|reels?|videos?|films?|posts?|shops?|stores?|students?|square)\b)"     # "two lakh followers" is no money
_NUM = r"(?:\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)"
_SUM = rf"(?:(?:{_NUM}|ek|do|teen|char|paanch|das|bees|pachas|sau|dedh|dhai|ondu|eradu|muru|nalku|aidu|hattu|ippattu|aivattu|nooru)(?:[ -]{_NUM})?(?: point {_NUM}| and (?:a )?half)?|(?:half )?an?|half)"
_DAY = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december|week|month|quarter|year|diwali|pongal|sankranti|ugadi|holi|new year|christmas|dasara|dussehra|onam|eid|ganesh chaturthi|weekend|summer)"
_EVERY = r"(?: (?:a|per|every|each) (?:week|month|day|year))?"
_MANY = rf"{_NUM}(?: (?:or|to) {_NUM})? (?:(?!(?:per|an?|for|each|every|of|and)\b)[a-z]+ )?(?:reels?|videos?|films?|ads?|posts?|shoots?|episodes?|shorts?|campaigns?)"
# What is worth a note: a word for it, and what has to be said. Only the words of the other side get onto the card, never something that was made up from them.
FACTS = [('Budget', re.compile(rf"(?:\b(?:rs|inr)\.? ?|[₹$] ?)\d[\d,.]*(?: ?{_UNIT}\b)?(?: {_MONEY}\b)?{_PER}|\b(?:{_SUM}(?: ?{_UNIT})?(?: to | or | and |-))?{_SUM} ?{_UNIT}\b(?:,? (?:and )?(?:\d{{1,2}},?\d{{3}}|{_NUM}(?:[ -]{_NUM})? ?(?:thousand|k))\b)?(?: {_MONEY}\b)?{_COUNTED}{_PER}"
                                rf"|\b(?:{_NUM} (?:to|or) )?(?:\d{{1,2}},\d{{2}},\d{{3}}|\d{{1,3}},\d{{3}}|\d{{5}})\b(?: {_MONEY}\b)?{_COUNTED}{_PER}|\b{_NUM}(?: {_NUM})?(?: ?(?:{_UNIT}|hundred))? {_MONEY}\b{_PER}", re.I)),
         ('Wants', re.compile(rf"\b{_MANY}{_EVERY}(?:(?:,| and|, and| plus) {_MANY}{_EVERY})*\b", re.I)),
         ('Problem', re.compile(r"\b(?:(?:our|my|the|main|biggest|only) (?:problem|issue|challenge|pain point) (?:is|was)|we(?:'re| are)?(?= (?:\w+ )?(?:struggling|facing|not getting|not happy|(?:don'?t|do not|didn'?t) get)\b)) (?P<x>.+)", re.I)),
         ('Needs', re.compile(r"(?<!\bdo )(?<!\bif )\b(?:we|i)(?:'re| are| am|'m)? (?:(?:also|really|just|mainly|basically|actually|only|now) )*(?:need|want|require|looking for|planning(?: for| on)?|would like)(?: to (?:have|get|make|do|see|create|shoot|show))?(?: (?:some|a|an|the))? (?!(?:to )?(?:ask|say|know|think|tell|check|talk|speak|discuss|thank)\b|(?:it|this|that|you|(?:some |more |a little )?time)\b)(?P<x>.+)", re.I)),
         ('When', re.compile(rf"\b(?:by|before|until|till|from|end of|after|on|in|for)(?: the)?(?: (?:next|this|coming|end of|first|second|last|week of))*(?: the)? {_DAY}\b(?: \d+)?|\b(?:by|before|until|till|from|after|on|around)(?: the)? \d{{1,2}}(?:(?:st|nd|rd|th)\b(?: of)?(?: {_DAY}\b)?| {_DAY}\b)|\b(?:in|within)(?: the next)? {_NUM}(?: (?:to|or) {_NUM})? (?:days?|weeks?|months?)\b|\b{_DAY} (?:ke pehle|se pehle|tak|munche)\b|\bnext {_DAY}\b|\bthis (?:week|weekend|month)\b(?! (?:is|was|has)\b)|\b(?:day after )?tomorrow\b|\bas soon as possible\b|\basap\b", re.I)),
         ('Decides', re.compile(rf"{_ASK} (?P<x>{_MY} {_WHO})\b|\b{_MY} {_WHO}(?= (?:has to |have to |needs? to |will )?(?:decide|approve|take the (?:final )?(?:call|decision))s?\b)", re.I))]
NO = re.compile(r"\bnot(?: \w+)? ?$", re.I)     # "not two lakhs" is no budget, "not more than two lakhs" is one
DEAR = re.compile(r"\b(?:expensive|costly|too (?:much|high)|a lot of money)\b", re.I)     # nor is a sum that is too much for them
# Words before it that make it something else: their turnover, a telephone number, films that are there already, a day in the past
ELSE = {k: re.compile(rf"\b(?:{v})\b[^.,?!]{{0,18}}$", re.I) for k, v in {'Budget': 'agency|agencies|studio|freelancer|others|else|they (?:are|ask|charge|take|quoted)|turnover|revenue|sales|rent|salary|salaries|profit|loan|number|code|we did|we made|earn', 'Wants': 'saw|seen|watched|posted|made|did|done|shot|liked|tried|first|last|those|these', 'When': 'opened|started|launched|founded|began|moved|was|were|did'}.items()}
_FILLER = re.compile(r"^(?:(?:uh|um|like|so|and|but|you know|basically|actually|something|maybe|i mean|that|to|for|about|of|okay|ok|yeah|right|just)\b[ ,]*)+", re.I)


def short(text, most=8):
    """The first words of it, up to where a new thought begins."""
    text = re.split(r"(?<!\brs)[.?!;](?!\d)|,? (?:but|because|so that|and then|which|if|since|and (?:we|i|they|it))\b", _FILLER.sub('', text.strip()), 1, re.I)[0].strip(' ,'); w = text.split()
    return ' '.join(w[:most]) + ('…' if len(w) > most else '')


def plain(text):
    """The words of a note that say what it is about."""
    return set(re.findall(r"[\w,.₹]+", text.lower())) - set('a an the per every each of for and by in on to week month year day their'.split())


def six(notes):
    """The card has room for six. An older day goes first. What they want, their budget, who decides and what its owner noted stay as long as possible."""
    while len(notes) > 6:
        w = [n[0] for n in notes]; i = w.index('When') if w.count('When') > 1 else next((w.index(x) for x in ('Needs', 'When', 'Problem', 'Wants', 'Budget') if x in w[:-1]), 0); notes = notes[:i] + notes[i + 1:]
    return notes


def notes(sentence):
    """What of one sentence is worth a note: (word for it, their words)."""
    out = []
    for word, what in FACTS:
        found = [m for m in what.finditer(sentence) if not (word in ELSE and ELSE[word].search(sentence, 0, m.start()) or word == 'Budget' and NO.search(sentence, 0, m.start()))]
        if not found or word == 'Budget' and DEAR.search(sentence) and 'budget' not in sentence.lower(): continue
        m = found[-1 if word == 'Budget' else 0]     # "two lakhs, no, two and a half lakhs"
        text = short(', '.join(m[0] for m in found[:3]), 12) if word == 'Wants' else short('x' in what.groupindex and m['x'] or m[0])
        if len(text) > 2 and not (word == 'Needs' and any(w == 'Wants' for w, _ in out)): out.append((word, re.sub(r'\b(?:my|our)\b', 'their', text, flags=re.I)))
    return out


ONES = dict(zip('one two three four five six seven eight nine ten'.split(), '1 2 3 4 5 6 7 8 9 10'.split())); _ONE = '|'.join(ONES)
# The ears for a call know Indian English, but not every word that is said here. These they write wrong again and again.
MISHEARD = [(re.compile(a, re.I), b) for a, b in (
    (r"\b(you|we|i|they|do|is|are|can|will|to|for|the|a|an|and|of|in|it|my|our|your|need|want|have)(?: \1\b)+", r'\1'),     # "how much do you you charge"
    (rf"\b({_ONE})\.(\d)\b", lambda m: f'{ONES[m[1].lower()]}.{m[2]}'), (rf"\b(half an?|half|\d+(?:\.\d+)?|{_ONE}) (?:lag|lack|lac|lagh)\b(?! (?:of|in|time|behind|between))", r'\1 lakh'), (rf"\b(\d+(?:\.\d+)?|{_ONE}) (?:blacks|laxs)\b", r'\1 lakhs'),
    (r"\blax\b(?= (?:per|a|for|every|each|only|total|budget)\b|[.,?!]|$)", 'lakhs'), (r"\b(half|\d+|one|two|three|four|five|six|seven|eight|nine|ten|few|some) (?:lax|lacks|lags)\b", r'\1 lakhs'),
    (r"\b(after|before|by|until|till|around|for) the valley\b", r'\1 Diwali'),
    (r"\b(?<!\byou )(?<!\bwhat we )(need|want|make|do|get|give us|give me|take|about|around|only|at least|minimum) for ((?:short |long |small )?(?:reels?|videos?|films?|ads?|posts?|shorts?))\b", r'\1 four \2'),
    (r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|few|some|more) (?:(?:reals?|rails)(?= (?:per|a|every|each|for|and)\b)|(?:wheels|deals)(?= (?:per|a|every|each) (?:week|month)\b))", r'\1 reels'))]
# Nobody ends a sentence with these words or with a bare small number. The ears set a full stop at every breath.
OPEN = re.compile(r"\b(?:a|an|the|my|our|your|their|to|for|of|with|and|or|but|is|are|was|be|around|about|roughly|maybe|like|ask|have|has|need|want|kind|sort|by|before|after|until|in|on|at|from|than|only|just|not|don'?t|can'?t|we|i|you|they|so|because|if|per|every)\.?$", re.I)
SUMS, REST, WHOLE, PART = re.compile(r"\b(?:lakhs?|thousand)[.,]?$", re.I), re.compile(r"(?:and )?(?:\d{1,2},?\d{3}|[a-z0-9]+(?:[ -][a-z0-9]+)? ?(?:thousand|k))\b", re.I), re.compile(rf"\b(\d|1\d|{_ONE})\.?$", re.I), re.compile(r"\d\d? (?=(?:lakhs?|crores?)\b)", re.I)
def joined(before, text):
    """Two pieces of one side as one text, without the full stop that was only a breath."""
    if not (OPEN.search(before) or SUMS.search(before) and REST.match(text)): return (before + ' ' + text).strip()
    return (before.rstrip(' .') + ' ' + (text if re.match(r"I\b", text) else text[:1].lower() + text[1:])).strip()
def put_right(text):
    for a, b in MISHEARD: text = a.sub(b, text)
    return text


NEVER = -10 ** 6
class Call(threading.Thread):
    """Follows the call that is going on right now, if there is one."""
    def __init__(self, folder=MEETINGS):
        super().__init__(daemon=True); self.folder, self.open = folder, False     # open: only while Jarvis is awake it reads along
        self.pen = threading.Lock(); self.forget()

    def forget(self):
        self.file, self.at, self.node, self.changed, self.began = '', 0, 0, -999, 0     # which notes, how far they were read, and when something was last added
        self.till = {}     # up to when each side was heard, so that no line counts twice, however the file is written
        self.said, self.news, self.notes, self.told = collections.deque(maxlen=900), collections.deque(maxlen=12), [], {}     # (when, who, words), what happened since somebody asked, what the other side wants, and when each piece of advice was last given
        self.theirs, self.line, self.sum = collections.deque(maxlen=8), '', ''     # the last pieces of the other side, their sentence that has no end yet, and the last one when it ended in a sum that can go on
        self.advised = -999     # when the last advice arose. Whatever Claude is asked later knows these words too
        self.own, self.saying, self.past = False, '', NEVER     # whether Jarvis hears this call by itself, what they are saying right now, and up to where that has brought advice already

    @property
    def on(self): return bool(self.file) and time.time() - self.changed < 90     # also when nobody speaks for a while

    def recent(self): return bool(self.said) and time.time() - self.changed < 2400

    def run(self):
        while True:
            time.sleep(.5 if self.on else 2.5)
            if not self.open: continue
            try: self.look()
            except (OSError, ValueError, KeyError, TypeError, AttributeError): pass     # a form of these notes that this does not know. Then there is no help, and nothing else breaks

    def newest(self):
        """The notes that somebody is writing at this moment."""
        now, found = time.time(), []
        for f in glob.glob(self.folder + '*/live.ndjson'):
            try: found.append((os.path.getmtime(f), f))
            except OSError: pass
        at, f = max(found, default=(0, '')); return f if now - at < 20 else ''

    def look(self):
        if self.own and self.on and (any(w == 'them' for _, w, _ in list(self.said)) or not self.flows(self.newest())): return     # it hears this one by itself. Never both, or every sentence would count twice. Only when Flow hears them and it does not, Flow counts from then on
        if self.own or not self.on:
            f = self.newest()
            if not f: return
            if f != self.file:
                with self.pen: self.forget(); self.file, self.began = f, time.time()
        s = os.stat(self.file); first = not self.node; fresh = self.node != s.st_ino or s.st_size < self.at     # just found, or written anew as a whole, which Flow does at least at the end
        if not fresh and s.st_size == self.at: return
        with open(self.file, 'rb') as o: o.seek(0 if fresh else self.at); raw = o.read()
        end = raw.rfind(b'\n') + 1; rows = []
        for l in raw[:end].split(b'\n'):
            try: r = json.loads(l) if l.strip() else {}
            except ValueError: continue
            who = r.get('speaker') if isinstance(r, dict) else None
            if isinstance(who, dict) and str(r.get('text') or '').strip(): rows.append(((r.get('endEpochMs') or 0) / 1000 or (0 if fresh else time.time()), 'them' if who.get('source') == 'system' else 'me', ' '.join(str(r['text']).split()), (r.get('startEpochMs') or 0) / 1000))
        with self.pen:
            if fresh: self.said.clear()
            self.node, self.at, self.changed = s.st_ino, end if fresh else self.at + end, s.st_mtime
            for when, who, text, start in rows:
                self.said.append((when, who, text)); last = self.till.get(who, 0); self.till[who] = max(last, when)
                if not first and (not fresh or when > last) and time.time() - when < 30: self.hears(when, who, text, start)     # what was said before it came, or while it slept, is known, but nobody needs an answer to that any more

    def flows(self, f):
        """Whether something of the other side stands in these notes since the call began."""
        if not f: return False
        with open(f, 'rb') as o: o.seek(max(0, os.path.getsize(f) - 20000)); rows = o.read().split(b'\n')
        for l in rows[-60:]:
            try: r = json.loads(l) if l.strip() else {}
            except ValueError: continue
            if isinstance(r, dict) and isinstance(r.get('speaker'), dict) and r['speaker'].get('source') == 'system' and (r.get('endEpochMs') or 0) / 1000 > self.began + 1: return True
        return False

    # ---- when Jarvis hears it by itself
    def begins(self, name):
        """A call begins, or the same one goes on after a short break."""
        now = time.time()
        with self.pen:
            if self.file != name: self.forget(); self.file, self.began, self.own = name, now, True
            self.changed = now

    def lives(self):
        """It is still going on, also when nobody says anything."""
        if not self.own: return
        self.changed = time.time()
        with self.pen:
            if self.line and not self.saying and self.theirs and self.changed - self.theirs[-1][0] > 3: self.ends()     # nothing came behind it, so that was the end

    def adds(self, who, text, start=0, sure=1):
        """Somebody has said this. Of a language that they do not know, the ears make some English words and are not sure of them. So nothing of that becomes a note."""
        text, now = put_right(text), time.time()
        with self.pen:
            if not self.own: return
            last = self.theirs[-1] if who == 'them' and self.theirs else (0, ''); m = WHOLE.search(last[1])
            if m and now - last[0] < 4 and PART.match(text):     # "one point five lakhs" comes as "One." and "5 lakhs"
                text = ONES.get(m[1].lower(), m[1]) + '.' + text; self.theirs[-1] = last[0], last[1][:m.start()].strip(); self.line = WHOLE.sub('', self.line).strip()
            self.changed = now; self.said.append((now, who, text))
            if who == 'them': self.saying = ''
            if who == 'me' or sure >= .62: self.hears(now, who, text, start)
            else: self.advise(now, text.replace(',', '')); self.ends(); self.theirs.append((now, text.replace(',', ''))); self.past = NEVER     # it hears single words there, with a comma behind each

    def catches(self, text):
        """What they are saying right now. The ears may still change it, but for advice it is enough, because there every second counts."""
        with self.pen:
            if self.own: self.saying = put_right(text); self.changed = time.time(); self.advise(self.changed, self.saying + '…')

    def mark(self, text=''):
        """A note that its owner wants. Without words of their own it is what the other side said last. Gives back what was noted."""
        with self.pen:
            text = ' '.join(text.split()[:14]) or short(self.saying or next((t for _, who, t in reversed(self.said) if who == 'them'), ''), 12)
            if text: self.notes = six([n for n in self.notes if n[1].lower() != text.lower()] + [('Note', text)]); self.news.append(('note', 'Note'))
            return text

    # ---- what it means
    def advise(self, when, text):
        """What to do about what they just said. While a sentence still grows, only what comes behind the last advice brings a new one, so the card does not jump."""
        before = ''
        for w, t in self.theirs: before = joined(before, t) if when - w < 12 else before
        both = joined(before, text); own = len(both) - len(text)
        for kind, (what, *_) in TACTICS.items():
            if when - self.told.get(kind, -999) < 100 or kind == 'ready' and (text[-1:] == '…' or when - self.began < 300): continue     # whoever is ready can wait for the end of the sentence, "let's do it" may go on with "next year"
            m = next((m for m in what.finditer(both) if m.end() > own and m.start() - own >= self.past and not OWN.search(both, 0, m.start())), None)
            if m: self.told[kind] = when; self.past = m.end() - own; self.news.append(('advice', kind)); self.advised = time.clock_gettime(time.CLOCK_UPTIME_RAW); break

    def hears(self, when, who, text, start=0):
        """One more piece of the talk. The pieces of Flow are only a few words long, so they are read together with the ones just before."""
        if who == 'me':
            if len(text.split()) > 5: self.theirs.clear()     # an answer was given
            return self.ends()
        self.advise(when, text)
        if self.theirs and start and start - self.theirs[-1][0] > 1.6: self.ends()     # a pause ends a sentence as well
        self.theirs.append((when, text)); self.past = NEVER; self.line = joined(self.sum if REST.match(text) and not self.line else self.line, text); self.sum = ''     # "one lakh.", a breath, "50,000 rupees"
        if text[-1] in '.?!' and not (OPEN.search(self.line) or WHOLE.search(self.line)) or len(self.line.split()) > 34: line = self.line; self.ends(); self.sum = line if SUMS.search(line) else ''     # "I have to ask." waits for "My partner first." lives() ends it when nothing comes

    def ends(self):
        """A sentence of the other side is complete: what of it is worth a note?"""
        line, self.line = self.line, ''
        for word, text in notes(line) if len(line.split()) > 2 else ():
            new = plain(text); old = next((n for n in self.notes if n[0] == word and (word == 'Decides' or word == 'Budget' and (' per ' in n[1]) == (' per ' in text) or len(new & plain(n[1])) * 2 >= max(1, len(new)))), None)     # said once more, perhaps better
            if old and (old[1].lower() == text.lower() or (new <= plain(old[1]) if word in ('Budget', 'Wants', 'When') else len(old[1]) >= len(text))): continue     # of a budget, a number and a day the last word counts
            if old: self.notes[self.notes.index(old)] = (word, text)
            else: self.notes = six(self.notes + [(word, text)])
            self.news.append(('note', word))

    def text(self, most=2400):
        """The last part of the talk, one row for each time somebody spoke."""
        rows = []
        with self.pen: said = list(self.said) + ([(0, 'them', self.saying)] if self.saying else [])     # also the sentence that they are in the middle of
        for _, who, text in said:
            if rows and rows[-1][0] == who: rows[-1][1] += ' ' + text
            else: rows.append([who, text])
        out = []
        for who, text in reversed(rows):
            most -= len(who) + len(text) + 3
            if most < 0: left = len(text) + most; out.append(f'{who}: … {text[-left:]}' if left > 40 and not out else '…'); break     # never more than that, however long one of them talks
            out.append(f'{who}: {text}')
        return '\n'.join(reversed(out))


class Far(threading.Thread):
    """Hears the other side of a call, with the small app Jarvis Calls. The sound comes from inside the Mac, so headphones make no difference, and nobody has to start a notetaker.
    The line is open only as long as Jarvis wants it: awake, in a call, and with its help not switched off. When it closes, the app hears nothing any more, and a while later it ends itself."""
    NOT = ['com.anthropic', 'in.voyage', 'com.openai', 'com.electron.wispr-flow', 'com.apple.speech', 'com.apple.VoiceOver']     # whose sound is never the other side, when everything is heard

    def __init__(self, call, wire, app):
        super().__init__(daemon=True); self.call, self.wire, self.app = call, wire, app     # wire: makes a line to that app. app: where it lies
        self.who, self.name, self.line, self.names, self.given = '', '', None, [], ''     # the program of the call, which call that is, the line while it hears, words that it should know, and the call that it left to Flow
        self.leave, self.state, self.speaks, self.spoke, self.asked, self.wrong, self.heard, self.doubted, self.last, self.began, self.wrote, self.behind = '', {}, False, 0, False, '', '', 0, (None, False), 0, 0, 0     # what macOS says about its permission, what the app last told about itself, whether they speak, when that last changed, whether macOS's question is there, the last trouble, the call of which something was heard, how often it had doubts, the last answer of theirs(), when they last began to speak, when a word of them last came, and how many seconds later than their voice their words come
        self.deaf, self.mark, self.anew, self.still = 0, 0, 0, 15     # for how many seconds they have spoken without a single word coming, from when that counts, when the engine was last started again for it, and after how many seconds without any sign the app counts as stuck

    def there(self): return os.path.isdir(self.app)

    def wants(self, who, name=''):
        """From now on it hears that program, or nothing."""
        if (who, name) != (self.who, self.name): self.who, self.name = who, name; self.close()

    def close(self):
        w, self.line, self.speaks = self.line, None, False
        if w: w.cut()

    def run(self):
        broke = 0
        while True:
            w, was = None, (self.who, self.name)
            if self.who and self.there():
                try: self.follow(self.who, self.name)
                except Exception as e: self.who and self.tells(f'{type(e).__name__}: {str(e)[:120]}')     # an app that ended, or does not answer. It is tried again in a moment
                w, self.line, self.speaks = self.line, None, False
                if w:
                    w.drop(); half = self.call.saying
                    if half: self.call.adds('them', half, 0, .7)     # what was heard of a sentence that broke off is not lost
            time.sleep(15 if self.who and self.leave == 'no' else .05 if (self.who, self.name) != was or w and time.time() - broke > 10 else 1.5 if self.who else .3)     # it heard until now: at once again, but not over and over
            if w: broke = time.time()

    def tells(self, what):
        """For whoever looks for a fault later. Never a word of the talk."""
        if what != self.wrong: self.wrong = what; print(f'{time.strftime("%H:%M:%S")} the call: {what}', flush=True)

    def asks(self, first=lambda: None):
        """Brings up macOS's own question whether this app may hear what the Mac plays. Only its owner can answer that. True: it was asked just now. `first` is done right before, and with False it is not asked now."""
        if self.asked or not self.there(): return False
        self.asked, w, new = True, self.wire(), False
        try:
            self.leave = w.ask(op='hello', wait=5).get('leave', '')
            if self.leave == 'not asked' and first() is not False: new = True; self.tells('macOS asks its owner for the sound'); self.leave = w.ask(op='ask', wait=600).get('leave', ''); self.tells('the sound is ' + {'yes': 'allowed'}.get(self.leave, 'not allowed')); self.leave == 'yes' and w.ask(op='quit', wait=5)     # begun afresh, the yes counts for certain
        except Exception as e: self.tells(f'macOS was not asked, {type(e).__name__}')
        w.drop(); self.asked = False; return new

    def follow(self, who, name):
        w = self.wire()
        try:
            for i in range(3):
                h = w.ask(op='hello', wait=5); self.leave, mine = h.get('leave', ''), h.get('mine', True)
                if mine: break
                time.sleep(.3)
            if not mine: self.given = name; w.drop(); return self.tells('it gives those words only to the Jarvis that Jarvis Start runs, and that is not this one. So I read what Flow writes')
            if self.leave in ('no', 'not asked'): w.drop(); return self.tells('no permission for the sound yet')
            names = [str(p.get('name') or '') for p in w.ask(op='programs', wait=5).get('programs') or []]
            if (who, name) != (self.who, self.name): return w.drop()     # closed in the meantime: then it does not even begin to hear
            w.ask(op='names', names=self.names[:300], wait=5); w.ask(op='listen', wait=5, **{'apps': begin(who, names), 'not': self.NOT})
        except Exception: w.drop(); raise
        if (who, name) != (self.who, self.name): return w.drop()     # it was over before it began
        self.line, self.doubted, self.deaf = w, 0, 0; self.call.begins(name); since = sign = time.time()
        while (who, name) == (self.who, self.name) and self.line is w:
            e = w.line(.5); self.call.lives()
            if not self.call.own: self.given = name; return self.tells('Flow hears it and I do not, so I read what Flow writes')
            if isinstance(e, dict): sign = time.time(); self.event(e, name)
            elif time.time() - sign > self.still: self.does('quit'); time.sleep(1.5); return self.tells('it was stuck, so it starts again')     # it says how it is every five seconds
            if self.unheard() > 25 and time.time() - self.anew > 180: self.anew = self.mark = time.time(); self.deaf = 0; self.tells('they speak and no words come, so its engine starts again'); self.does('again')
            if self.heard != name and self.doubted < 3 and time.time() - since > 25 * (self.doubted + 1): self.doubted += 1; threading.Thread(target=self.doubts, daemon=True).start()     # it takes more than three seconds, and what they say in them must not wait

    def does(self, op, **q):
        """One request on a line of its own, because the other one only brings what is heard."""
        w = self.wire()
        try: return w.ask(op=op, wait=5, **q)
        except Exception as e: self.tells(f'{op} did not work, {type(e).__name__}'); return {}
        finally: w.drop()

    def unheard(self): return self.deaf + (time.time() - max(self.mark, self.spoke) if self.speaks else 0)     # so many seconds of speaking without a word of it

    def event(self, e, name):
        kind = e.get('ev')
        if kind == 'words':
            text, sure = ' '.join(str(e.get('text') or '').split()), e.get('sure', -1)
            if not text: return
            self.deaf, self.mark = 0, time.time()
            if self.wrote < self.began: self.behind = min(2.4, max(self.mark - self.began, .8 * self.behind))
            self.wrote = self.mark
            if self.heard != name: self.heard = name; self.tells('the first words of the other side are there')
            if e.get('final'): self.call.adds('them', text, e.get('from') or 0, sure if sure >= 0 else 1)
            else: self.call.catches(text)
        elif kind == 'voice':
            if self.speaks and not e.get('on'): self.deaf = self.unheard()
            if e.get('on') and not self.speaks: self.began = time.time()
            self.speaks, self.spoke = bool(e.get('on')), time.time()
        elif kind == 'state':
            self.state = e; self.speaks = self.speaks and bool(e.get('on')); self.tells(('hears ' + (e.get('way') or 'nothing yet') if e.get('on') else 'waits for its program') + (', it plays' if e.get('plays') else ', it plays nothing') + (', sound comes' if e.get('flows') else ', no sound comes') + f', {e.get("rate", 0):.0f} Hz' + (f', opened {e["opens"]} times' if e.get('opens', 0) > 1 else '') + (', ' + str(e['trouble'])[:90] if e.get('trouble') else ''))

    def doubts(self):
        """Not a word so far. Is it quiet over there, or does it listen in the wrong place? When the Mac plays something and the program of the call seems silent, it listens to everything from now on."""
        w = self.wire()
        try:
            r = w.ask(op='compare', seconds=3, wait=9); a, b = r.get('all') or 0, r.get('apps') or 0; self.tells(f'not a word yet. Loudness of everything {a:.4f}, of its program {b:.4f}')
            if a > .003 and b < .0004: w.ask(op='tune', ways=['all', 'all clock'], wait=5)
        except Exception as e: self.tells(f'could not compare, {type(e).__name__}')
        w.drop()

    def close_by(self): return bool(self.line) and (self.speaks or time.time() - self.spoke < max(1.2, self.behind + .4))     # they speak, or did a moment ago, and their last words may still be on the way

    def here(self): return bool(self.line) and (self.speaks or time.time() - self.spoke < 6)     # they were heard just now, so the call goes on, also when its program has let go of the microphone. After hanging up nobody is heard any more

    def late(self): return bool(self.line) and self.wrote < self.began and (self.speaks or time.time() - self.spoke < 2.8)     # they speak, and not one word of it is there yet. So nobody knows whether what is heard are their words

    def theirs(self, said):
        """Whether these words only came out of the loudspeaker, because the other side has just said the same. The ears of Jarvis leave out what the Mac plays, but not always all of it. What a client says is never a wish or a yes."""
        if not self.line: return False
        same = said, len(self.call.said), self.call.saying, self.speaks, int(time.time())     # the same question comes fifty times a second
        if self.last[0] != same: self.last = same, self.echoes(said)
        return self.last[1]

    def echoes(self, said):
        now, mine = time.time(), re.findall(r"[a-z0-9']+", put_right(said).lower())
        with self.call.pen: other = re.findall(r"[a-z0-9']+", ' '.join([t for w, who, t in list(self.call.said)[-8:] if who == 'them' and now - w < 9] + [self.call.saying]).lower())
        if not mine or not other or len(mine) < 3 and not self.close_by() and now - self.spoke > 3: return False
        return sum(b.size for b in difflib.SequenceMatcher(None, mine, other, False).get_matching_blocks()) >= .75 * len(mine)


def begin(who, names):
    """How the names of all programs begin that belong to the one with the microphone. A browser plays through helpers, and macOS gives those a name of their own."""
    who = {'com.apple.safari': 'com.apple.WebKit', 'com.apple.facetime': 'com.apple.avconferenced'}.get(who.lower(), who); first = '.'.join(who.split('.')[:3])
    same = sorted({n[:len(first)] for n in names if n.lower().startswith(first.lower())} | {first})
    return same + (['org.mozilla'] if 'mozilla' in first.lower() else [])
