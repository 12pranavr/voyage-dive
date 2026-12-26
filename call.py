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

_DAYS = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december|diwali|christmas|new year|dasara|dussehra|ugadi|pongal|sankranti|holi|onam|eid|ganesh chaturthi|weekend)"
_SHORT = r"(?:reels?|videos?|films?|ads?|clips?|shorts?|movies?|commercials?|teasers?|trailers?|documentar(?:y|ies)|animations?|shoots?)"     # what a film studio makes
_WILL = r"(?:will|do|can|would|could|shall|are|did)"
_AMOUNT = r"(?:(?:rs|inr)\.? ?|[₹$] ?)?(?:\d[\d,.]*\d|\d|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|eighteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|half|an?|ek|do|teen|paanch|das|pandra|pandrah|bees|pach[ai]s|dedh|dhai|hattu|ippattu|aivattu)(?:[ -](?:one|two|three|four|five|six|seven|eight|nine|point \w+|and a half|a))?(?: ?(?:to|or|-) ?(?:\d[\d,.]*|\w+(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?))? ?(?:k|l|lakhs?|lacs?|crores?|cr|thousand|hazaa?r|saa?vira|laksha|rupees|rs)\b"     # a sum with its unit
_BIG = r"(?:(?:rs|inr)\.? ?|[₹$] ?)?\d{1,3}(?:,\d{2,3})+(?: (?:rupees|rs))?|(?:(?:rs|inr)\.? ?|[₹$] ?)\d[\d,.]*|\d{5,6}(?: (?:rupees|rs))?"     # 15,000 and 1,50,000 need no unit
_LIMIT = r"(?:around|about|roughly|approx(?:imately)?|under|below|within|less than|not more than|no more than|max(?:imum)?|up ?to|at most|only|just|near(?:ly)?|between|somewhere(?: around)?)"
_THINGS = r"(?! ?(?:%|percent|(?:\w+ )?(?:reels?|videos?|films?|ads?|posts?|people|persons|seconds?|secs?|minutes?|mins?|days?|weeks?|months?|years?|followers?|views?|shops?|branches|outlets|staff|employees|customers?|clients?|members|o'?clock|am|pm|times|products?|shots?|locations?|members?|percent|k(?:m|g))\b))"

# What the other side says, how that is called on the card, and what to do about it: first the words to say, then the question to ask back, then at most one thing to keep in mind. The first kind that fits counts. Every line has to be read in a second, while somebody is waiting for an answer. No price and no result that nobody has set.
TACTICS = {
    'why you': (r"\bwhy should (?:we|i) (?:choose|pick|hire|take|go with|work with|trust|give (?:it|this) to) you\b|\bwhy (?:you|your (?:studio|agency|company|team))\b(?! (?:need|want|ask|say|are|do|think)\b)|\bwhat makes you(?:r (?:studio|agency|company|work|team|videos|films))? (?:so )?(?:different|better|special|unique)\b|\bhow are you(?:r \w+)? (?:different|better)\b|\bwhat(?:'s| is) (?:so )?(?:special|different|unique|your (?:usp|speciality|specialty|strength))\b|\b(?:difference|different) (?:between you|from (?:the )?(?:others?|other (?:agencies|studios|people)))\b|\baap (?:hi )?kyon\b", 'Why you and not somebody else',
                'Say: “Judge us by the work. I show you one film close to yours.”', 'Ask: “What matters most to you: the look, the speed or the price?”', 'Never talk badly about the others'),
    'ready': (rf"\b(?:when|how soon|how|where) (?:can|do|shall|should|will|could) (?:we|you|i) (?:{_GO}|proceed|go ahead|book{_END}|sign)\b|\bwhat(?:'s| is| are) the next steps?\b|\b(?:let(?:'?s| us)|we can|can we|shall we|we want to|i want to|(?:we|i)(?:'re|'m| are| am) ready to) (?:do it(?: then)?{_END}|{_GO}|go ahead|proceed|sign|finali[sz]e|lock (?:it|this))\b|\bcan you {_GO}|\bgo with you{_END}|\b(?:send|share)(?: (?:me|us))? (?:the |your )?(?:invoice|contract|agreement|bank details|payment (?:link|details)|upi)\b|\b(?:deal|done deal|it'?s a deal|sounds good, let'?s)\b{_END}|\b(?:we|i)(?:'re| are|'m| am) in{_END}", 'They are ready. Stop selling',
              'Say: “Great, let us do it. I send you one page today.”', 'Ask: “Which day shall we start, and who approves on your side?”', 'Fix the date and the first payment now'),
    'others': (r"\b(?:another|other|different|existing|current|cheaper) (?:agency|agencies|vendors?|studios?|freelancers?|production house|quotes?|quotations?|editors?)\b|(?<!\bthe )(?<!\bour )\b(?:another|other|different) compan(?:y|ies)\b|\balready (?:working with|work with|tied up|signed)\b|\balready (?:\w+ ){0,3}(?:agency|agencies|vendor|freelancer|editor|videographer)\b|\balready have (?:someone|somebody|a (?:team|guy|person))\b|\bhave (?:our|my) own (?:team|editor|guy|people|videographer|person)\b|(?<!\byou a )\bfreelancers?\b|\bin ?-?house (?:team|editor|guy|person)\b|\b(?:someone|somebody) (?:else )?(?:is (?:doing|giving|making|offering|charging)|does|do|for|who|told|quoted|offered|charges?)\b(?! (?:you|from|has|have|is)\b)|\bothers (?:are )?(?:charg|giv|offer|quot|do(?:ing)?\b)\w*|\bmy (?:nephew|cousin|friend|brother|son|daughter)\b[^.?!]{0,12} (?:edits?|shoots?|makes? (?:videos?|reels?)|does (?:it|this|videos?|reels?))\b|\bcomparing\b|\bcheaper (?:elsewhere|somewhere|than you)\b|\b(?:found|got) (?:an? )?cheaper\b|\b(?:we|i) (?:can |could |will |already )?(?:get|got|find|found) (?:it|this|that|the same|same)(?: \w+)? (?:for|in|at) (?:just |only )?(?:less|half|\d|five|ten|fifteen|twenty)|\b(?:does|do|did|charges?|gives?|quoted|offered)(?: (?:me|us|it|this|that|the same|same|only|just|a|video|thing))* (?:for |in |at )?(?:just |only )?(?:5|10|five|ten) ?(?:k|thousand)\b", 'They look at somebody else',
               'Say: “Good that you compare. Look at the work first, then the price.”', 'Ask: “What do you like there, and what is missing?”', 'Never talk badly about them'),
    'discount': (rf"(?<!\bour )\bdiscounts?\b|(?<!\bour )\b(?:best|final|last) (?:price|rate|offer)\b|\bnegotia(?:ble|te|tion)\b|\b(?:lower|reduce|decrease|cut|bring down|adjust|match) (?:the |your |this |that |their )?{_PRICE}\b|\b(?:best|lowest|least|minimum) (?:that )?you can (?:do|go|give|offer)\b|\bround (?:it |this )?(?:off|down)\b|\b(?:reduce|lower|bring) it (?:down|to|a (?:bit|little))\b|\b(?:anything|something) (?:about|on) (?:the |your )?{_PRICE}\b|\byou (?:do|make|give|offer)\b[^.?!]{{0,25}} (?:cheaper|for free|better (?:price|rate|deal|offer)|(?:for|in|at) (?:rs\.? ?|₹ ?)?[\w,.]+(?: \w+)? ?(?:k|thousand|lakhs?|rupees))\b|\b{_PRICE} (?:down|lower|kam|kadime)\b|\b(?:do|make|get|done) (?:it |this |that )?(?:for|in) (?:a (?:bit|little) )?(?:less|lower)\b|\b(?:any|some|a) (?:cheaper|smaller|lower) (?:option|package|plan|version)s?\b|\bcome down(?: (?:a (?:bit|little)|little|more|further|on (?:the|your) {_PRICE}|to (?:rs\.? ?|₹ ?)?(?:\d[\d,]{{3,}}|[\w,.]+(?: \w+)? ?(?:k|thousand|lakhs?|rupees)))\b|{_END})|\b(?:kam|kadime) (?:kar|maa?d|ho sak|ho jaa?y|nah?in? ho|aagutt|hoga|mein|me)\w*|\b(?:thoda|thodi|kuch|kuchh|swalpa) (?:aur )?(?:kam|kadime|discount|less)\b", 'They want it cheaper',
                 'Say: “I can come down if we make it a little smaller.”', 'Ask: “What can we leave out: one video, the length or a shoot day?”', 'Then stay quiet. Never just cut the price'),
    'price': (rf"{_NOT}\b(?:expensive|costly|pricey|overpriced|m[ae]h[ae]?ng[aei]|dubaari)\b|(?<!\bour )\b(?:{_PRICE}|\d+ ?k|thousand|lakhs?|rupees)(?:'s| is| are| was| seems?| looks?| feels?| sounds?)? {_SO}(?:higher|high|much|big|steep)\b|\bon the higher side\b|(?:\b(?:is|was|that'?s|it'?s|sounds like|seems)(?: \w+)? a lot of money\b)|(?:^|[.?!] )(?:(?:oh|no|hmm?|hum|okay|sorry|sir|way|far|a bit|little|still)\b[, ]*)*too (?:much|high)(?= ?(?:[.?!,]|$|for (?:us|me)\b|sir\b|man\b|bro\b))|\b(?:it|that|this)(?:'s| is| was) {_SO}(?:too (?:much|high)\b(?! (?:work|time|effort|detail|information|trouble)\b|…)|high(?= for\b|[.,?!]|$)|(?:lot|big amount|huge amount)(?= of money| for\b|[.,?!]|$))|\bso much for (?:one|a|this|just)\b|\bexpect\w*\b[^.?!]{{0,20}} (?:so|that|this) much\b|\b(?:more than|above) (?:what )?(?:we|i) (?:had |have )?(?:planned|thought|expected|in mind)\b|\bover budget\b|\ba bit much\b|\btoo steep\b|\b(?:out of|over|above|beyond|not in|not within) {_MY} budget\b|\b(?:can'?t|cannot|can not|couldn'?t) (?:afford|(?:spend|pay|give) (?:that|this|so) much)\b"
              r"|\b(?:no|not|don'?t have|do not have|limited|tight|less|small|low) (?:(?:that|the|a|enough|so|this|much|any|kind|of) ){0,4}(?:budget|money|funds)\b|\b(?:budget|money|funds) (?:is|are|was) (?:(?:very|too|a|bit|little|quite|really|so) ){0,3}(?:low|less|tight|small|limited|not (?:that|so) (?:much|big|high))\b|\b(?:zyada|jaa?sti) (?:hai|ho gay|ho rah|lag|ide|aa[yg])\w*|\bitna (?:zyada|kyon|mehenga)\b", 'They said: too expensive',
              'Say: “I hear you. It has to be worth it for you.”', 'Ask: “Too much compared to what: another offer or your budget?”', 'No discount yet. Less for less, never the same for less'),
    'guarantee': (r"\bwhat (?:if|happens if) (?:i|we|my \w+|our \w+|they|he|she) (?:do(?:es)?(?: not|n'?t) (?:really )?(?:like|love|approve|want)|(?:am|are|is|'m|'re) not (?:happy|satisfied|convinced))\b|\bif (?:i|we) (?:do(?: not|n'?t) like|(?:am|are|'m|'re) not (?:happy|satisfied))\b|\b(?:refund|money ?back|return (?:the|my|our) money)\b|\bpasand nah?in?\b|\b(?:if|agar) (?:it|the (?:video|film|result)) (?:is|turns out|comes out) (?:bad|not good|wrong)\b", 'What if they do not like it',
                  'Say: “You approve the script first, so there are no surprises at the end.”', 'Ask: “What would make you say: this is exactly right?”', 'Promise only what you can keep'),
    'payment': (rf"\b(?:payment|pay) (?:terms?|options?|structure|schedule|plan|method|mode|process|milestones?|kaise|kab)\b|\b(?:how|when) (?:do|does|should|will|would|must) (?:we|i|the payment|payment)(?: have to| need to)? (?:pay|work|happen|be)\b(?! (?:able|there|live|ready)\b)|\b(?:how much|what|any|kitna|the) advance\b|\badvance (?:payment|amount|do you|is|dena|kitna|percent|how much)\b|\bpay(?:ing)? (?:in advance|upfront|in (?:parts|instal?lments|two|three|steps)|after (?:delivery|the|it|completion|work)|later|monthly|half|fifty)\b|\binstal?lments?\b|\bemi\b|\b(?:give|provide|send|get|need|have|raise|make|want)(?: (?:me|us|a|an|the|proper|you))* (?:gst|tax|proper) ?(?:invoice|bill|number)?\b|(?<!including )(?<!with )(?<!plus )\bgst\b(?! (?:number is|extra)\b)|\b(?:cash|upi|cheque|bank transfer|online)(?: payment)? (?:is )?(?:okay|ok|fine|possible|accepted)\b|\b(?:upfront|down ?payment)\b", 'They ask about the payment',
                'Say: “I write the payment steps into the offer, so it is clear.”', 'Ask: “What suits you: two parts, or small steps along the way?”', 'Never start without a first payment'),
    'changes': (r"\b(?:how many|number of|any|free|unlimited|more|some|few|small|further|extra|make|ask for|want|do) (?:free |small |more |any |some |the )?(?:changes?|revisions?|corrections?|iterations?|edits(?! videos)|re-?edits?|modifications?|rounds)\b(?! (?:in|to) (?:our|the) (?:menu|team|business|company|office|market|plan)\b)|\brevisions?\b|\b(?:can|could|may) (?:we|i) (?:change|edit|correct|modify)\b|\bif (?:we|i) (?:want|need|have) (?:to change|(?:some |any |a )?changes?)\b|\bbadal (?:sakte|sakta|sakti|denge)\b|\bchanges? (?:included|allowed|possible|free|extra|karenge|kitne)\b", 'They ask about changes',
                'Say: “You approve the script first, so later only small changes are left.”', 'Ask: “Who gives the feedback, so that we get it all in one go?”', 'Write into the offer how many rounds are included'),
    'rights': (r"\b(?:who|whose) (?:will |would |does )?(?:owns?|own(?:ed|s)? by|has the rights?|property|copyrights?|holds?)\b|\b(?:copyrights?|ownership|usage rights?|full rights|the rights|all rights|licen[sc]e|licensing)\b|\b(?:raw|source|project|original|open) (?:files?|footage|clips?|videos?)\b|\b(?:can|may|could) (?:we|i) (?:use|run|post|reuse|share|upload) (?:it|this|that|them|these|the (?:video|film|reel)s?|your)\b|\bwill (?:it|the (?:video|film)s?|they) (?:be|belong to) (?:ours|mine|us|me)\b|\bmusic (?:rights?|licen[sc]e|copyright)\b", 'They ask who may use it',
               'Say: “Good point. We write down exactly what you can use and where.”', 'Ask: “Where do you want to use it, and for how long?”', 'Raw files, music, actors: settle them now, in writing'),
    'charge': (rf"\bhow much (?:(?:do|will|would|did) (?:you|we|i|it|this|that) (?:charge|take|ask|want|cost|be|have to|need to)|does (?:it|this|that|the|one|an?)|will|would|is|are|for|it|money|budget (?:do|should|will|is))\b|\bwhat(?:'s| is| are| will be| would be) (?:the |your )?(?:(?:total|final|approximate|rough|exact) )?{_PRICE}\b(?! (?:include|of the food)\b)|\bwhat (?:do|does|did|will|would)\b[^.?!]{{0,25}} (?:cost|charge)\b|\bhow do you (?:charge|price|bill)\b|\bwhat (?:packages?|plans?|rates?) (?:do|are)\b|\b(?:tell|give)(?: (?:me|us))? (?:(?:the|your|an?|rough|approximate|ballpark|total|exact) ){{0,3}}(?:{_PRICE}|estimate|figure)\b|\bkitna (?:hai|hoga|lagega|lagta|charge|paisa|doge|loge|lenge|lete|kharcha|rate|padega)\b|\beshtu (?:aagut\w+|charge|ide|duddu)\b|\b(?:kitna|eshtu){_END}|\bkitne (?:ka|mein|me|paise|rupaye)\b|\b(?:price|rate|cost|charges?|bele) (?:kya|kitna|eshtu|enu|yenu|batao|bataiye|bolo|boliye)\b|(?:^|[.?!,] ?)(?:and |so |okay |ok |the |your |then )*(?:price|pricing|cost|charges|rates?|quotation) ?\?|\bhow much{_END}", 'They ask for the price',
               'Say: “It depends on two things. Then you get one clear number.”', 'Ask: “What should the film do for you, and how long should it be?”', 'Then one calm number, what is in it, and stop talking'),
    'more': (rf"\bwhat (?:else|more|other (?:things?|services?|work|stuff)|all(?: (?:things?|services?))?) {_WILL} (?:you|we|i|be)\b|\bwhat (?:else|more)(?: (?:is|are) (?:there|included|possible)| do you| can| will| with)?{_END}|\bwhat (?:else|other)(?: \w+)? (?:do you|can you|will you|is there|is included|comes?|you)\b|\banything (?:else|more|extra)(?: (?:you|that|can|will|included|we)\b|{_END})|\b(?:apart from|other than|besides|beyond) (?:this|that|it|these|the (?:video|film|reel)s?)\b|\bwhat (?:services|kind of (?:work|services|{_SHORT})|types? of (?:work|services|{_SHORT})) (?:do|can|will|all) (?:you|we)\b|\bwhat (?:do you|does your \w+) (?:do|offer)(?: exactly| actually)?{_END}|\b(?:aur|or) (?:kya|kuch|kuchh)(?: kya)?(?: (?:kar|mil|de|do|hai)\w*|{_END})|\b(?:innu|bere) (?:enu|yenu)\b|\bsome(?:thing)? (?:extra|more) (?:for|from|in|with) (?:this|that|the|you|it)\b", 'They ask what else you can do',
             'Say: “From the same film we can also cut short reels and an ad.”', 'Ask: “What helps you more now: more videos, or one stronger film?”', 'Offer one extra that fits their goal, not a list'),
    'deliver': (rf"\b(?:what|which|how many)(?! (?:views?|leads?|clients?|customers?|followers?|sales|enquiries|days?|weeks?|months?|changes?|revisions?|people|members|if)\b)(?: \w+){{0,3}} {_WILL} (?:you|we|i)(?: guys| people| all)?(?: going to| gonna| \w+)? (?:deliver|give|provide|offer|get|receive|make for|include|produce|be (?:delivering|giving|providing|getting|making)|send us)\b(?! (?:if|started|back|paid|to know|discount)\b)|\bwhat(?:'s| is| are| all is| all) (?:the |your |all )?(?:included|includes?|covered|deliverables?|in (?:it|this|that|the (?:package|price|offer))|part of)\b|\bwhat (?:do|does|will|would|can) (?:it|this|that|the (?:package|price|offer|amount))(?: \w+)? (?:include|cover|contain|have|get (?:me|us))\b|\bdeliverables?\b|\bwhat (?:are|will) (?:we|i) (?:get|getting|receive|paying for)\b|\bwhat (?:do )?(?:you|we|i) (?:deliver|get|give|provide)\b(?! (?:to|back|started|if)\b)|\b(?:for|in|at|with) (?:{_AMOUNT}|{_BIG}|that|this|this (?:price|amount|money|much|budget)|that (?:price|amount|money|much|budget))[, ]+what\b|\bwhat (?:for|in|at) (?:{_AMOUNT}|{_BIG}|that (?:price|amount|money)|this (?:price|amount|money))|\b(?:does|will|would|is) (?:it|that|this|the (?:price|package))(?: also)? (?:include|cover)\b|\b(?:is|are) (?:the )?(?:\w+ ){{1,2}}included\b|\bkya(?: kya| sab)? (?:milega|milenge|doge|denge|dete|deliver|include|shamil|aayega)\b|\bitne (?:mein|me) kya\b|\benu (?:kodt|sigutt|kodutt)\w*|\bhow many (?:\w+ )?{_SHORT} (?:{_WILL}|for|in)\b", 'They ask what they get',
                'Say: “The finished video: idea, script, production, edit and sound, ready to post.”', 'Ask: “Where will you use it first: Instagram, your website or ads?”', 'Name number, length and changes. Then stop talking'),
    'time': (rf"\bhow (?:long|much time|many (?:days|weeks|months)|fast|quick(?:ly)?)\b(?! (?:have you|has|is your (?:contract|company)|did you|are you|were|should (?:it|the|a|each) \w+ ?(?:be)?|will the (?:video|film|reel) be|is the (?:video|film|reel)|are the (?:videos|reels)|have)\b)|\b(?:when|by when|how soon) (?:can|will|would|do|could|shall|is|are) (?:you|we|i|it|this|the|that)(?: \w+){{0,3}} (?:deliver\w*|get|have|see|receive|ready|done|finish\w*|complete\w*|give|send|expect|live|come)\b|\b(?:delivery|turn ?-?around|production) (?:time|date|period|timeline)\b|\b(?:what(?:'s| is| are| will be) (?:the |your )?)(?:time ?-?(?:line|frame)|deadline|schedule|eta|duration of the (?:project|work))\b|\btime ?-?lines?\b(?= ?\?)|\b(?:can|could|will|would) (?:you|we|it|this|the (?:video|film|reel)s?)(?: \w+){{0,5}} (?:by|before|within|in|until) (?:the )?(?:\d+|one|two|three|four|five|six|seven|ten|a|this|next|tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend|month|week|diwali|new year|{_DAYS})\b(?! (?:lakhs?|k|thousand|rupees|reels?|videos?|films?|year)\b)|\bkab (?:tak|milega|milegi|hoga|ready|denge|doge|deliver)\b|\bkitn[aei] (?:din|time|dino|samay|hafte)\b|\b(?:eshtu dina|yavaga (?:sigutt|kodt|ready|mugi)\w*)|\bjaldi (?:chahiye|ho sakta|kar sakte|mil)\b", 'They ask how long it takes',
             'Say: “Once the script is approved, I give you a fixed date.”', 'Ask: “Is there a day when it must be live?”', 'Name only a date that you can surely keep'),
    'ai': (r"\b(?:is|are|will|would|was|were|does|do) (?:it|this|that|these|they|the (?:\w+ )?(?:video|film|reel|people|actor|voice|model|face)s?)(?: all| fully| completely| really| be| only| made| done| shot| going to be| made with| made by| with| by| using)* (?:ai\b|a\.i\b|artificial|computer)|\b(?:ai|a\.i\.?) (?:or|and|versus|vs|ya) (?:real|actual|shoot|shot|normal|live|camera|human)\b|\b(?:real|actual|live|proper|normal) (?:shoot|shooting|people|actors?|camera|footage|video)(?: or| ya| and) (?:is it |will it be |just |only )?(?:ai|a\.i|animation|animated|computer)\b|\b(?:do|does|will|would|can|is|are|how) (?:the |an? |your )?(?:ai|a\.i\.?)(?: \w+){0,3} (?:look|looks|feel|real\w*|natural|fake|good|work|works|quality|people|made|done)\b|\b(?:look|looks|looking|feel|feels|seem|come out) (?:\w+ )?(?:real|realistic|fake|artificial|natural|like (?:a )?(?:real|ai|a\.i|robot|cartoon))\b(?= ?(?:\?|enough|or|with ai|in ai))|\b(?:can|will|would) (?:people|anyone|anybody|customers|they|we|you) (?:notice|tell|know|see|find out)\b[^.?!]{0,20}\b(?:ai|a\.i|fake|real|not real)\b|\b(?:do|will|are) you (?:actually |really |also )?(?:shoot(?:ing)?|film(?:ing)?|using|use|using) (?:it |with |the )?(?:ai\b|real|a camera|camera|for real|live|or)|\b(?:is|will) (?:it|there)(?: be)? (?:a |any )?(?:real|live|actual|proper) (?:shoot|shooting|video|footage)\b|\bai (?:se|hai|hi|wala)\b(?: \w+)?|\basli (?:shoot|log|video)\b", 'They ask: is it AI or real',
           'Say: “Some of it is made with AI, some filmed. I tell you which.”', 'Ask: “Do you want real people in it, or is AI fine?”', 'Show one example. Never hide that it is AI'),
    'faces': (r"\bwho (?:will|would|is going to|is|should|can) (?:be |come |act |speak |talk |appear |star |present |feature )*(?:in (?:it|this|the)|act|appear|on camera|speak|talk|the (?:actor|model|voice|face|presenter|anchor|person)|present|come (?:in|on))\b|\b(?:do|will|can|would|could) (?:you|we|i|it)(?: \w+){0,3} (?:actors?|models?|influencers?|celebrit(?:y|ies)|voice ?-?(?:overs?|artists?)|anchors?|presenters?|dubbing)\b|\b(?:actors?|models?|voice ?-?(?:overs?|artists?)|anchors?|influencers?) (?:included|extra|will|kaun|do you|are|cost|from (?:your|our)|kahan)\b|\bwho(?:se)? (?:voice|face)\b|\bwho (?:will|would|is going to|does|gives?|is)(?: \w+){0,2} (?:voice|acting|dubbing)\b|\bwill there be(?: \w+){0,2} (?:voice|actors?|models?|people|faces?)\b|\bwhich (?:actors?|models?|voice|language will)\b|\bdo (?:i|we)(?: \w+)? (?:have|need) to (?:act|be in (?:it|the)|come on camera|speak|face the camera|appear)\b|\b(?:can|should|could) (?:i|we|my (?:staff|team|wife|husband|father))(?: \w+)? (?:be|act|come|appear|speak) (?:in|on) (?:it|the|this|camera)\b|\b(?:actor|model|voice)s? (?:kaun|kon|yaaru)\b|\bkaun (?:hoga|rahega|aayega|bolega|act)\b", 'They ask who will be in it',
              'Say: “It can be your own people, an actor, or only a voice.”', 'Ask: “Whom do your customers trust: you, a customer or an actor?”', 'Say at once if an actor or a voice costs extra'),
    'script': (r"\b(?:who|will you|do you|can you|would you|are you)(?: \w+){0,3} (?:writes?|write|writing|make|makes|give|provide|prepare|do|does|help with|handle|create|creates) (?:the |a |our |an |us |me |with |any )*(?:script|story|storyline|story ?board|concept|content|idea|dialogues?|copy)s?\b|\b(?:do|should|must|will) (?:we|i)(?: \w+){0,2} (?:give|write|provide|send|bring|have|need|prepare|share)(?: \w+){0,3} (?:script|story|idea|concept|content|storyline)s?\b|\bwhat (?:will|would|should|is|can) (?:the |be the |our )?(?:script|story|storyline|concept|idea|theme)\b|\b(?:script|story|concept|idea|content) (?:kaun|kon|kya|from (?:your|you|our|us)|by (?:you|us)|included|will be|yaaru|who)\b|\b(?:any|some|have you|got any) (?:ideas?|concepts?|suggestions?)(?: for| about| in mind|\s*\?)|\bwhat do you (?:suggest|recommend|have in mind|think we should)\b|\bwhat (?:kind|type|sort) of (?:script|story|concept|idea)\b", 'They ask about the script or idea',
               'Say: “We write the script, and you approve it before we start.”', 'Ask: “What is the one thing people should remember after the film?”', 'Give one idea in one sentence, not three'),
    'from us': (r"\bwhat (?:do|will|would|all do|else do|should|must) (?:you|we|i)(?: \w+)? (?:need|require|want|have to (?:give|do|send|prepare|provide|arrange)|give you|provide|send you|prepare|arrange)(?: (?:from|to give|to do|on|by) (?:us|me|our|my|the)?\b[^.?!]{0,16})?(?= ?[.?!,]|$)|\b(?:from|on|at) (?:our|my) (?:side|end)\b(?=[^.?!]{0,24}\?)|\bwhat(?:'s| is) (?:needed|required|our (?:part|role|job)|my (?:part|role|job))\b|\b(?:humse|hamse|mujhse|humein|hame) kya (?:chahiye|karna|dena)\b|\bdo you need (?:anything|something|any (?:photos|details|material|files|information))\b", 'They ask what you need from them',
                'Say: “Three things: your goal, your logo with photos, and one contact person.”', 'Ask: “Can you send me the logo and some photos today?”', 'Give them a day for it, then it really comes'),
    'process': (r"\bhow (?:does|do|will|would|is|did) (?:it|this|that|the (?:process|whole (?:thing|process)|work|project|shoot|production)|all this|you (?:guys )?(?:work|do (?:it|this|that)|make (?:it|this|them|these|the|a|ai|your)|create|go about|shoot|plan)|everything|things)(?: \w+)? ?(?:work|go|happen|done|run|function|look|start|be done|made|proceed)?(?= ?[.?!,]|$| in\b| with\b| from\b| for\b| exactly\b| step\b)|\b(?:what(?:'s| is| are| will be)|explain|tell (?:me|us) about|walk (?:me|us) through|take (?:me|us) through|describe|understand) (?:me |us )?(?:the |your |whole |entire |full |exact )*(?:process|procedure|steps|workflow|work ?flow|way of working|method)\b|\bkaise (?:hoga|hota|karte|karenge|kaam|banate|banega|work)\b|\bprocess (?:kya|kaisa|kaise|enu|hege)\b|\bhege (?:maa?d|work|aagutt)\w*|\bstep by step\b", 'They ask how it works',
                'Say: “Four steps: we talk, you approve the script, we produce, you get it.”', 'Ask: “Who on your side will approve the script?”', 'Keep it to these steps. No technical words'),
    'examples': (rf"\b(?:show|send|share|see|watch|have|got|look at|check|view|any|some|few)(?: (?:me|us|you|a|an|the|any|some|few|one|two|more|of|your|other|similar|previous|past|old|earlier|recent|related|to|sample|demo|best|existing))* (?:examples?|samples?|portfolio|show ?reel|previous (?:work|{_SHORT})|past (?:work|{_SHORT})|demo(?: \w+)?|references?|case stud(?:y|ies)|your (?:\w+ )?(?:work|{_SHORT}))\b(?! (?:to|on) (?:whatsapp|mail|email))|\b(?:what|which|how many)(?: \w+){{0,3}} (?:have you|did you|you have|you'?ve)(?: \w+)? (?:done|made|worked on|shot|created|produced)\b|\bkaam (?:dikha|dekh)\w*|\b(?:sample|portfolio|video|example) (?:hai|dikha\w*|dekh\w*|torisi|ide)\b|\bpehle (?:kiya|banaya|kaam)\b", 'They want to see your work',
                 'Say: “Sure, I show you one that is close to yours.”', 'Ask: “What do you like in it, and what should be different?”', 'Show one or two, not ten. Then be quiet'),
    'quality': (r"\b(?:what|which|how(?:'s| is| will)?|will|is|good|best|same)(?: \w+){0,4} (?:quality|resolution|cameras?|equipment|format|size|ratio)\b(?! (?:of life|food|time)\b)(?=[^.?!]{0,40}\?)|\b(?:is|will|in|does)(?: \w+){0,3} (?:4k|8k|full hd|hd)\b(?=[^.!]{0,20}(?:\?|$))|\bquality (?:kaisi|kaisa|kya|hege|will|good|same)\b|\bwhat (?:camera|equipment|quality|resolution|software|tools?)(?: \w+)? (?:do|will|is|are|you)\b|\bvertical or horizontal\b", 'They ask about the quality',
                'Say: “We make it for the place where people will see it.”', 'Ask: “Will they watch it on the phone or on a big screen?”', 'Show one finished film in full size'),
    'team': (r"\bwho (?:will|would|is going to|is|are) (?:be )?(?:work(?:ing)?|handl(?:e|ing)|do(?:ing)?|mak(?:e|ing)|edit(?:ing)?|shoot(?:ing)?|manag(?:e|ing)|responsible|my (?:contact|point)|the (?:contact|director|editor)|our (?:contact|point)|in your team|taking care)\b(?!…| the…| (?:the |our |a )?(?:script|voice|acting|dubbing)\b)|\bhow (?:big|large) is your (?:team|company|studio)\b|\bhow many (?:people|members)(?: \w+){0,3} (?:team|studio|company|work(?:ing)?|you have|do you have|will come|on this|for this|come)\b|\b(?:do you have|is there) (?:a|your own|an) (?:team|studio|crew)\b|\b(?:are you|is it) (?:alone|a (?:team|company|freelancer|one man)|just you|only you)\b|\bwhom? (?:do|should|will|can) (?:i|we) (?:contact|call|talk to|speak to|coordinate with)\b", 'They ask who does the work',
             'Say: “I am your contact from the first day to the last.”', 'Ask: “How do you like to stay in touch: WhatsApp, calls or mail?”', 'Name the people who really work on it'),
    'where': (r"\bwhere (?:are you|is your (?:office|studio|team|company)|do you (?:sit|shoot|work|stay)|will (?:you|we|it|the shoot)(?: \w+)? (?:shoot|happen|be|film)|will the shoot|should we shoot|are you (?:based|located))\b(?! (?:going|coming|right now|calling)\b)|\b(?:which|what) (?:city|place|location|area) (?:are|do|is|will)\b|\b(?:are|r) you (?:based|located|from) (?:in|near|here|out)?\b(?! (?:the )?(?:agency|google|team))|\b(?:do|will|can|would) you (?:travel|come (?:to (?:our|my|the) (?:place|location|shop|factory|gym|cafe|restaurant|hotel|school|city|site|store|clinic|showroom)|here|down here)|shoot (?:at|in) (?:our|my))\b|\bneed to come to your (?:studio|office)\b|\b(?:office|studio) (?:kahan|kidhar|elli)\b|\bkahan (?:se|pe|par|ho|hai)\b(?: \w+)?", 'They ask where you are, or where you shoot',
              'Say: “We can plan it all online, and shoot where it looks best.”', 'Ask: “Where should we shoot: at your place or somewhere else?”', 'Say at once if travel costs extra'),
    'also': (rf"\b(?:can|could|do|will|would|are|may) (?:you|your team)(?: guys| people)? (?:also|even|as well)\b(?! (?:hear|see|open|share your|repeat|call|tell|send|show|give me)\b)|\b(?:can|could|do|will|would) you(?: guys| people)?(?: \w+){{1,7}} (?:as well|too|also|bhi)(?= ?[.?!,]|$)(?<!\bhear me too)|\b(?:can|could|do|will|would) you(?: guys| people| also)? (?:do|make|create|handle|manage|run|help (?:us |me )?with|take care of|design|build|edit|provide|offer|shoot|post|write|take)(?: (?:the|a|an|our|my|some|any|also|it|for|us|in|on|with|and|full|complete|all))* (?:photos?|photography|photo ?shoots?|pictures|websites?|social media|instagram(?: \w+)?|posts?|posting|page|account|ads?|ad campaigns?|marketing|logos?|branding|graphics?|posters?|banners?|brochures?|drone(?: \w+)?|3d|animations?|animated|cartoons?|thumbnails?|subtitles?|captions?|music|jingles?|songs?|podcasts?|events?|weddings?|documentar(?:y|ies)|tv \w+|product \w+|menu|packaging|hindi|kannada|tamil|telugu|english|malayalam|marathi|other languages|different languages|all (?:the )?languages|many languages)\b|\b(?:photos?|website|posting|ads|branding|drone|logo|social media) (?:bhi|kooda|too|also)\b", 'They ask if you can do that too',
             'Say: “Good idea. I put it into the offer as its own point.”', 'Ask: “What should it do for you, and how often do you need it?”', 'Say yes only to what you can really do'),
    'decides': (rf"(?:{_ASK}|\b(?:run (?:it|this) by|show (?:it|this) to)) {_MY} {_WHO}\b|\bnot (?:my|the only one) (?:decision|call|who decides)\b|\bnot the decision ?-?maker\b|\b(?:can'?t|cannot|can not) decide (?:(?:this|it|that|anything) )?(?:alone|(?:by )?myself|on my own)\b|\b(?:have|need) to (?:ask|check with|talk to) (?:him|her|them)\b|\bdecision (?:is|lies) with\b|\b(?:discuss|check|talk|decide) (?:it |this |that )?internally\b|\b{_WHO} (?:has|have|needs?|will have) to (?:decide|approve|see|agree)\b|\b{_WHO} (?:will )?(?:decides?|approves?|takes? (?:(?:the|all|these|such|final) ){{1,2}}(?:calls?|decisions?))\b|\bneeds? (?:an )?approval\b|\b(?:discuss|talk|speak|check)(?: \w+){{0,3}} (?:with|to) {_MY} (?:\w+ )?{_WHO}\b", 'Somebody else decides',
                'Say: “Makes sense. Let us make it easy for them.”', 'Ask: “What will they ask first? Shall we do a short call together?”', 'Give them three points to take along'),
    'think': (r"(?<!\byou )(?<!\bwere )\b(?:think|thinking) (?:about|over|on) (?:it|this|that)\b|\b(?:let (?:me|us)|(?:need|have|want) to|will|we'll|i'll) think(?= (?:over|it|and)\b|[.?!]|$)|\b(?:get|call you) back(?= to you\b| (?:by|on|tomorrow)\b|[.,?!]|$)|\b(?:will|'ll|and) revert\b|\blet you know\b(?! (?:the|which|where|our|my)\b|…)|(?<!\bpeople )(?<!\bthey )\b(?:need|give (?:me|us)) (?:some|a little|little|more|a few) (?:time|days)\b|\bgive (?:me|us) (?:two|three|a couple of|\d) days\b|\bsleep on it\b|\bsome thought\b|\b(?:we'll|we will) see(?=[.?!]|$)|\bnot (?:so |very |really |100 percent )?(?:sure|convinced)\b(?! (?:if|whether)(?: (?:you|my)\b|…)|…)", 'They want to think about it',
              'Say: “Sure, take your time. Let me make it easier for you.”', 'Ask: “What is still open: the price, the timing or something else?”', 'Fix the next call: a day and a time'),
    'later': (r"\bnot (?:right )?now\b|\bnot at the moment\b|\bnot the right time\b|\bon hold\b|\bnext (?:month|quarter|year) maybe\b|\b(?:let'?s|let us|maybe|may be|can we|could we|(?<!\byou can )call (?:me|us)|(?:we can|we'll|we will|i'll|i will) (?:do|start|talk|decide|see|think|plan|look|discuss|connect|speak|call|come back))\b[^.?!]{0,30}\b(?:later(?! today)|next (?:month|quarter|year)|after (?:the )?(?:diwali|pongal|sankranti|ugadi|holi|new year|festival|season|launch))\b|\b(?:i|we)(?:'m|'re| am| are) (?:\w+ ){1,2}busy\b|\blet(?:'?s| us) wait\b|\bcome back to (?:this|it|that)\b", 'They say: not now',
              'Say: “That is fair. We can also start small, with one video.”', 'Ask: “What will be different then?”', 'Fix the day when you call again'),
    'trust': (r"(?<!\bwe )\bguarantee\w*\b|\bhow (?:do|can|will) (?:i|we) (?:know|trust|be sure)\b|\bwhat (?:if|happens if) (?:nobody|no one|(?:it|this|that|the|we|i|people)\b[^.?!]{0,30}(?:\bnot\b(?!…)|n't\b(?!…)|\b(?:do|does|did|wo|ca|is|are|was)nt\b(?!…)|\bfails?\b))|\b(?:any|do you have|show (?:me|us)|some) (?:proof|results?|testimonials?|reviews?)\b|\brisky?\b|\bbad experience\b|\b(?:burn\w*|wasted|lost) (?:\w+ )?money\b|\b(?:will|does|did|do|can) (?:it|this|these|reels|videos|a video|the video|ai) (?:really |actually |even )?(?:work|help|bring|get (?:me|us))\b|\b(?:don'?t|do not) think (?:it|this|that|reels|videos)(?:'ll| will| would)? (?:works?|helps?)\b|\bhave you (?:ever |guys )?(?:worked (?:with|for|in|on)|(?:done|made|shot|handled) (?:any|something|this|this (?:kind|type)|such|similar|it|videos?|reels?|films?|ads?|for|a))\b|\b(?:last|previous|earlier) (?:agency|guy|vendor|studio|editor|person)\b|\b(?:we|i)(?:'ve| have)? (?:already |also )?tried (?:this|that|it|reels?|videos?|ads?|instagram|marketing|everything)\b|\bhow many (?:leads|clients|customers|views|followers|enquiries|sales)\b|\bwhat (?:results?|returns?)\b|\broi\b|\bis (?:it|this) (?:really )?worth\b|\b(?:do you have|any|how much|what|your|enough) (?:\w+ )?experience\b(?=[^.!]{0,30}\?)|\bhow (?:experienced|old) (?:are you|is your)\b|\b(?:bharosa|guarantee) (?:kya|kaise|hai)\b", 'They are not sure it works',
              'Say: “Fair question. Let me show you the closest work we have done.”', 'Ask: “What would you need to see to feel sure?”', 'Tell one true story: before, after, one number'),
    'send': (r"(?<!\bwill )(?<!'ll )(?<!\bwe )(?<!\bi )\b(?:send|share|mail|email|e-mail|whatsapp|forward)(?: (?:me|us|it|over|across)){0,2} (?:(?:the|your|some|all|a|an|more|that|those|on|few|of) ){0,3}(?:(?<=your )(?:work|reels|videos|films)|(?<=on )whatsapp|(?<=an )e-?mail|(?<=a )(?:mail|message)|details?|proposal|quote|quotation|pdf|deck|portfolio|information|info|brochure|profile|samples?|presentation|everything|rate card|price list|links?)\b|\bin writing\b|\bdo you have (?:an?|any|some) (?:brochure|portfolio|deck|pdf|rate card|presentation|profile)\b", 'They want it in writing',
             'Say: “Gladly. You get one clear page, so that you can decide.”', 'Ask: “What must be in it, and when shall we talk about it?”', 'Fix the next call before you hang up'),
    'no need': (r"\bnot interested\b|\b(?:don'?t|do not) (?:really )?(?:need|require) (?:it|this|that|(?:any (?:more )?|an? )?(?:videos?|reels?|films?|ads?|agency|marketing)|any(?:thing| of (?:it|this|that))|more|your)\b|\bno need(?: (?:for|of) (?:it|this|that|any|videos?|reels?|marketing)\b| (?:right )?now\b|[.,?!]|$)|\bwe(?:'re| are) (?:fine|happy|okay|good) (?:as (?:we are|it is|of now)|for now|with (?:what|how|our))\b|\b(?:do|doing|make|making|manage|managing|handle|handling)\b(?: \w+){0,3} (?:ourselves|on our own|myself)\b|(?<!n't )(?<!\bnot )\b(?:get|getting|have) (?:enough|plenty of) (?:clients|customers|business|work|orders|leads)\b|\bdon'?t (?:do|believe in) (?:\w+ )?(?:marketing|ads|advertising|social media|videos|reels)\b|\b(?:customers|clients|buyers) are not on\b|\b(?:is|are) enough for (?:us|me)\b|\bdon'?t see (?:the|any) (?:point|need|use|benefit)\b", 'They see no need',
                'Say: “Fair enough. One question, then I leave you in peace.”', 'Ask: “How do new clients find you today, and are they enough?”', 'Still no? Thank them and leave the door open'),
    'budget': (rf"\b(?:expensive|costly|too (?:much|high))\b[^.?!]{{0,60}}\bbudget\b[^.?!]{{0,24}}(?:{_AMOUNT}|{_BIG})|\bbudget\b(?:'s| is| was| would be| will be| range| of| for (?:this|it|that|the \w+)| i have| we have|:|,)* ?(?:(?:is|of|in|the|only|really|like|maybe|something|say|range|{_LIMIT})\b[ ,]*)*(?:{_AMOUNT}|{_BIG}|\d{{2,3}}{_THINGS}(?![\w,.]*\d)(?= ?(?:[.,!]|$|to\b|max|only|or\b|for\b|per\b|sir\b)))"
               rf"|(?:{_AMOUNT}|{_BIG})(?: rupees)?(?:'s| is| was| would be)? (?:\w+ )?(?:my|our|the|total|a) (?:\w+ )?(?:budget|limit|max(?:imum)?)\b|\b(?:we|i)(?:'re|'m| are| am| have| can| could| will| would| only)*(?: (?:only|just|thinking|willing|looking|ready|planning|to|of|at|around))* (?:spend|pay|afford|invest|do|go|manage|stretch|have|kept|keep|set aside|spending|budgeted|give)(?: (?:you|only|just|to|up|up ?to|for|it|this|that|in|a|total|of|{_LIMIT}))* (?:{_AMOUNT}|{_BIG}){_THINGS}(?! (?:followers|for (?:rent|salary|salaries)))|\b(?:thinking|looking|planning|hoping)(?: (?:of|at|for|like|something|somewhere|in|the|range|{_LIMIT}))* (?:{_AMOUNT}|{_BIG}){_THINGS}|\b(?:spend|pay|afford|invest|go)(?: (?:only|just|{_LIMIT}))* \d{{2,3}}(?= ?(?:[.,!]|$))"
               rf"|(?:^|[.?!,] ?)(?:(?:uh|um|hmm|so|okay|ok|yeah|yes|yep|see|sir|well|like|maybe|say|actually|it'?s|it is|that'?s|i think|i guess|we (?:have|can do)|i (?:have|can do)|some|something|in the range of|{_LIMIT})\b[ ,]*)*(?:{_AMOUNT}|{_BIG})(?: ?(?:to|or|-) ?(?:{_AMOUNT}|{_BIG}))?(?:,? (?:only|max(?:imum)?|at most|rupees|per (?:month|video|reel|film)|a month|each|total|in total|or so|something|approx(?:imately)?|tops|sir|i think|for (?:everything|now|this|it|one|the (?:video|film|whole thing))|is (?:fine|okay|ok|good|what (?:we|i) have|all (?:we|i) have)|we can do|i can do|tak|ke andar|hai|se zyada nah?in?))*(?=[.!]|$|, (?:that'?s|not more|max|only|sir|per|for|can)\b)"
               rf"|(?:^|[.?!] ?)(?:(?:uh|um|so|okay|ok|yeah|see|sir|maybe|like|it'?s|i think)\b[ ,]*)*(?:around|about|under|below|within|max(?:imum)?|roughly|not more than|up ?to) \d{{2,3}}(?:(?: ?(?:to|or|-) ?\d{{2,3}})?(?: (?:max(?:imum)?|only|or so|something|sir))?)(?=[.!]|$)|\bbudget (?:kam|zyada nah?in?|\d+|itna|sirf)\b|\b(?:{_AMOUNT}) (?:tak|ke andar|budget)\b", 'They named their budget',
               'Say: “Thank you, that helps. Let me tell you what fits into that.”', 'Ask: “Is that for one video, or for everything together?”', 'Too low? Make it smaller, not cheaper'),
    'urgent': (rf"\b(?:it'?s|it is|this is|that is|very|bit|little|quite|really|kind of) urgent\b|\burgent(?:ly)?{_END}|\b(?:we|i) (?:need|want|require|must have) (?:it|this|them|that|the (?:video|film|reel)s?|everything|(?:a|one) \w+)(?: \w+)? (?:by|before|within|in|latest|on|for|until) (?:the )?(?:next |this |end of |first |\d+(?:st|nd|rd|th)?\b|{_DAYS}|tomorrow|today|one|two|three|four|five|ten|launch|opening|event)|\b(?:as soon as possible|asap|at the earliest|immediately){_END}|\b(?:launch|opening|event|deadline)(?:'s| is| date is)(?: \w+){{0,2}} (?:on|in|by|next|this|coming) (?:the )?(?:\d+(?:st|nd|rd|th)?|{_DAYS}|week|month|one|two|three|weekend)\b|\bjaldi chahiye\b", 'They need it soon',
                'Say: “Good to know. Then the script comes first, this week.”', 'Ask: “What happens on that day, and who approves quickly?”', 'Say yes only if you can surely keep the day'),
    'problem': (r"\b(?:our|my|the|main|biggest|only|real) (?:problem|issue|challenge|pain point|struggle)s? (?:is|are|was)\b(?!…)|\bwe(?:'re| are)(?: \w+)? (?:struggling|facing|not getting|losing|not able to)\b(?! (?:hear|see|the link|you|join)\b)|\b(?:we|i) (?:don'?t|do not|didn'?t|hardly|barely) get (?:enough |any |many |much |new )*(?:customers?|clients?|leads|orders|enquiries|inquiries|views|bookings|sales|reach|response|footfall|walk ?-?ins|admissions|patients)\b|\b(?:nobody|no one|not many people|few people|people don'?t) (?:knows?|sees?|watch(?:es)?|comes?|finds?|visits?)(?: about)? (?:us|our|it|here|to)\b|\b(?:sales|views|reach|footfall|bookings|business|engagement) (?:is|are|have|has|went|gone)(?: \w+){0,2} (?:down|low|slow|dropped|dropping|poor|dull|stuck|less)\b|\bgrahak nah?in?\b", 'They told you their problem',
                'Say: “Then the film gets exactly one job: to change that.”', 'Ask: “What have you tried so far, and what came out of it?”', 'Say it back in their words before you offer'),
    'wish': (rf"\b(?:we|i)(?:'re|'m| are| am|'d)?(?: \w+)? (?:need|want|require|looking for|look for|would like|like to (?:have|make|get|do)|planning|thinking of|thinking about|interested in|searching for)(?: (?:to|make|have|get|do|create|shoot|some|a|an|the|one|two|three|four|five|six|eight|ten|\d+|of|kind|for|new|good|nice|proper|small|simple|short|few|couple|like|your|you|making|doing|having|getting|really|full|complete|high|\w+))? ?(?:[\w-]+ ){{0,4}}?{_SHORT}\b(?! (?:script|now|by|before|within|until|on|in (?:\d|one|two|three|a|this))\b)(?!…)|\b(?:mujhe|humein|hame|humko|namge|namage|nange) (?:\w+ ){{0,4}}{_SHORT} (?:chahiye|banana|banwana|beku|bekagide)\b|\b{_SHORT} (?:chahiye|banana hai|banwana hai|beku|bekagide)\b", 'They say what they want',
             'Say: “Good. Let me say it back, so that I get it right.”', 'Ask: “What should people do after they have seen it?”', 'Then ask for the length, the place and the date'),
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
_WANT = r"(?:need|want|require|looking for|look for|planning(?: for| on)?|would like|'d like|like to (?:have|make|get|do)|interested in|thinking (?:of|about)|searching for|go for|start with|begin with|it(?:'s| is| will be| should be| has to be|'ll be))(?: (?:to|for|on|make|have|get|do|create|shoot|some|an?|the|one|doing|making|getting|kind of|like|really|just|also|only|basically|mainly|new|first))*"
_NOUNS = r"(?:(?!(?:your|the|an?|and|or|in|of|for|to|is|are|was|were|we|i|you|it|need|want|have|had|some|this|that|these|those|any|no|make|get|do|more|like|see|saw|send|about|with|on|my|our|please|also|just|only|by|from|at)\b)[\w'-]+ ){0,3}"
_LANG = r"(?:hindi|english|kannada|tamil|telugu|malayalam|marathi|bengali|gujarati|punjabi|urdu|konkani|tulu|hinglish)"
_PLAT = r"(?:instagram|insta|youtube|facebook|linkedin|whatsapp status|google ads|meta ads|meta|snapchat|twitter|tv|television|(?:our |the )?(?:website|showroom|reception|exhibition|homepage))"
_LOOKS = r"(?:cinematic|premium|luxur\w+|emotional|funny|fun|humou?r\w*|modern|classy|elegant|simple|clean|minimal\w*|energetic|fast|slow|calm|traditional|colou?rful|dark|bright|realistic|real|natural|professional|trendy|viral|aesthetic|youthful|raw|documentary|animated|cute|serious|informative|catchy|rich|high ?-?end|stylish|royal|warm)"
_LESS, _LEAST = r"(?:under|below|within|(?:less|not more|no more) than|max(?:imum)?|at most|not above|only)", r"(?:at least|minimum|more than|above|starting (?:from|at))"
FACTS = [('Budget', re.compile(rf"(?:\b(?:rs|inr)\.? ?|[₹$] ?)\d[\d,.]*(?: ?{_UNIT}\b)?(?: {_MONEY}\b)?{_PER}|\b(?:{_SUM}(?: ?{_UNIT})?(?: to | or | and |-))?{_SUM} ?{_UNIT}\b(?:,? (?:and )?(?:\d{{1,2}},?\d{{3}}|{_NUM}(?:[ -]{_NUM})? ?(?:thousand|k))\b)?(?: {_MONEY}\b)?{_COUNTED}{_PER}"
                                rf"|\b(?:{_NUM} (?:to|or) )?(?:\d{{1,2}},\d{{2}},\d{{3}}|\d{{1,3}},\d{{3}}|\d{{5}})\b(?: {_MONEY}\b)?{_COUNTED}{_PER}|\b{_NUM}(?: {_NUM})?(?: ?(?:{_UNIT}|hundred))? {_MONEY}\b{_PER}"
                                # "my budget is around 20", "we can spend 25", and a bare "around 20" as the whole answer
                                rf"|(?:(?<=budget is )|(?<=budget of )|(?<=spend )|(?<=afford )|(?<=pay ))(?:(?:around|about|under|below|within|only|just|max|maximum|up to|between) )*\d{{2,3}}(?: (?:to|or) \d{{2,3}})?(?= ?(?:[.,!](?!\d)|$|only\b|max\b|for\b|per\b))|^(?:(?:so|um|uh|yeah|okay|maybe|like|see|sir)\b[ ,]*)*(?:around|about|under|below|within|max|maximum|up to) \d{{2,3}}(?: (?:to|or) \d{{2,3}})?(?= ?[.!]?$)", re.I)),
         ('Wants', re.compile(rf"\b{_MANY}{_EVERY}(?:(?:,| and|, and| plus) {_MANY}{_EVERY})*\b", re.I)),
         ('Video', re.compile(rf"(?:\b{_WANT} |^(?:(?:so|yes|yeah|okay|basically|mainly|first|and|an?|one|the|some)\b[ ,]*)*)(?P<x>{_NOUNS}{_SHORT}\b(?: (?:for|about|of|showing|to show|that shows?|to promote|to launch|to explain|with) (?:(?!\b(?:by|before|within|because|but|per|every|and we|so that)\b)[^.,?!])+)?)", re.I)),
         ('Length', re.compile(rf"\b(?:(?:around|about|under|below|maximum|max|at most|not more than|less than|up to|only|at least|between) )*(?:{_NUM}|an?|half an?)(?:[ -](?:to|or|and)?[ -]?{_NUM})?(?: and a half)?[ -]?(?:seconds?|secs?|minutes?|mins?)\b(?: (?:each|long|max(?:imum)?|or less|only|not more|per (?:video|reel|film)))*", re.I)),
         ('Language', re.compile(rf"(?:\b(?:in|language (?:is|will be|should be)|also|both|be) (?:both |only |mostly |mainly )?(?=(?:{_LANG})\b)|\b(?=(?:{_LANG})(?:(?:,| and|,? or| with) {_LANG})* (?:voice|subtitles?|captions?|version|dubbing|script|both|is (?:better|fine|enough|preferred|best)|will (?:be|do)|only|mostly)\b)|^(?:(?:yes|yeah|so|mostly|only|mainly|both|first)\b[ ,]*)*(?=(?:{_LANG})(?:(?:,| and|,? or|,? also) {_LANG})*(?: (?:only|both|mostly|please|mainly))?[.!]?$))(?P<x>{_LANG}(?:(?:,| and|,? or| plus| with|, and) (?:also )?{_LANG})*(?: (?:voice ?-?over|voice|subtitles?|captions?|version|dubbing|only|both))*(?:,? with {_LANG} (?:subtitles?|captions?))?)", re.I)),
         ('Where', re.compile(rf"\b(?:for|on|to|in) (?:our |the |my )?(?P<x>{_PLAT}\b(?:(?:,| and|,? or| plus| also|, and)+ (?:on |for |our |the |also )*{_PLAT}\b)*(?: (?:ads?|page|shorts|reels|stories|campaign|channel|only))?)", re.I)),
         ('Style', re.compile(rf"\b(?:should|must|has to|have to|want|need|needs to|make it|like|looks?|feels?|style|prefer|something|keep it|more|be)\b(?: (?:it|to|be|look|feel|something|a|an|the|very|really|quite|more|bit|little|super|fully|like|as|and|have|video|film|reel|kind|of|some))* (?P<x>{_LOOKS}\b(?:(?:,| and| but|, but|, and) (?:(?:a|very|bit|little|also|not|too|still|more|really) )*{_LOOKS}\b)*(?: (?:look|feel|style|tone|vibe|music))?(?:,? (?:like|similar to) (?!that\b|this\b|it\b)(?:an? |the )?\w+(?: \w+)?)?)|\b(?P<y>(?:similar to|just like|same as|like) (?:the |an? )?(?:apple|nike|netflix|amul|zomato|swiggy|tanishq|bollywood|hollywood|movie|film trailer|documentary)\b(?: \w+)?)", re.I)),
         ('Audience', re.compile(r"\b(?:target (?:audience|group|customers?|market)|(?:our|my) (?:main |typical )?(?:customers?|clients?|audience|buyers?|guests?|patients?|students?|visitors)) (?:is|are|will be) (?!not\b|happy\b|asking\b|very\b|good\b|important\b|waiting\b|coming\b)(?P<x>.+)", re.I)),
         ('Goal', re.compile(r"\b(?:(?:we|i)(?:'re| are| am|'m)? (?:(?:also|really|just|mainly|basically|actually|only|now) )*(?:need|want|looking|trying|planning|would like|hoping)|(?:the |our |my )?(?:main |only )?(?:goal|aim|idea|purpose|objective|plan) is) (?:for |to )?(?P<x>(?:(?:get|have|bring(?: in)?|attract|reach|sell|find) )?(?:more|new|better|good|quality) (?:customers?|clients?|leads|orders|bookings|sales|enquiries|inquiries|students|admissions|patients|members|followers|views|reach|walk ?-?ins|visibility|awareness|business|people)\b.*|(?:promote|grow|increase|sell|launch|explain|attract|advertise|improve|market|boost|reach|introduce|announce|show(?:case)?|build (?:our|a|the|my|trust)|fill|hire|recruit|tell (?:our|the|people)) .+)", re.I)),
         ('Business', re.compile(r"\b(?:we|i)(?:'re| are|'m| am|'ve| have)? (?:(?:just|also|now|currently|recently) )?(?:run|own|have|got|opening|launching|running|opened|started|starting|manufactur\w*|sell|open)(?: (?:a|an|the|our|my|own))* (?P<x>(?:(?!(?:to|in|for|with|and|of|a|the|any|no|your|enough)\b)[\w'-]+ ){0,3}(?:gyms?|caf[eé]s?|restaurants?|hotels?|resorts?|homestays?|schools?|colleges?|academy|clinics?|hospitals?|salons?|spas?|shops?|stores?|showrooms?|boutiques?|factor(?:y|ies)|bakery|bakeries|brand|start ?-?up|studio|real estate|jewell?ery|dealership|coaching (?:centre|center)|outlets?|branch(?:es)?|company|business|farm|villas?|apartments?|project)\b(?! (?:to|plan|partner)\b).*)", re.I)),
         ('Problem', re.compile(r"\b(?:(?:our|my|the|main|biggest|only|real) (?:problem|issue|challenge|pain point|struggle) (?:is|was)(?: that)?|we(?:'re| are)?(?= (?:\w+ )?(?:struggling|facing|not getting|losing|not happy|(?:don'?t|do not|didn'?t|hardly|barely) get)\b)) (?P<x>.+)|\b(?P<y>(?:nobody|no one|not many people|few people) (?:knows?|sees?|watch(?:es)?|comes?|finds?|visits?)\b.+|(?:sales|views|reach|footfall|bookings|business|engagement) (?:is|are|have|has|went|gone)(?: \w+){0,2} (?:down|low|slow|dropped|dropping|poor|dull|stuck|less)\b.*)", re.I)),
         ('Worry', re.compile(r"\b(?:(?:my|our|the|main|only|one|biggest) (?:concern|worry|fear|doubt) (?:is|was)(?: that)?|(?:i am|i'm|we are|we're) (?:(?:a|bit|little|very|really|just|also|only|quite) )*(?:worried|afraid|scared|concerned|nervous|doubtful)(?: (?:about|of|that|if|because))*) (?P<x>.+)|\b(?P<y>(?:last|previous|earlier|old) (?:agency|guy|vendor|studio|editor|freelancer|company|person|team) .+|(?:(?:should|must|does|do|did|can)(?:n'?t| not)|(?:don'?t|do not) want (?:it|them|this) to|not) (?:to )?(?:look|feel|sound|be) (?:too )?(?:fake|cheap|like ai|artificial|plastic|boring|robotic|like an ad|low quality)\b.*|bad experience\b.*|(?:we|i) (?:already |also )?tried (?:.+?)(?:did(?:n'?t| not)|nothing|no (?:result|response|leads|sales)|failed|wasted?)\b.*|(?:wasted|lost|burn\w*) (?:\w+ )?money\b.*)", re.I)),
         ('Needs', re.compile(r"(?<!\bdo )(?<!\bif )\b(?:we|i)(?:'re| are| am|'m)? (?:(?:also|really|just|mainly|basically|actually|only|now) )*(?:need|want|require|looking for|planning(?: for| on)?|would like)(?: to (?:have|get|make|do|create|shoot|show))?(?: (?:some|a|an|the))? (?!(?:to )?(?:ask|say|know|think|tell|check|talk|speak|discuss|thank|go|leave|drink|eat|sleep|rest|join|see|be|take|hear|understand|start|come|call|meet|pay|spend|share|show you|send|change my|stop|wait|finish|run|buy|do|decide|confirm|look|give|put|keep|mention|add|clarify|introduce my|say)\b|(?:(?:some|an?|the|more|my|little) )*(?:it|this|that|you|him|her|them|your|me|my \w+ to|(?:some |more |a little |little )?time|coffee|tea|water|breaks?|minutes?|moments?|seconds?|favou?r|holiday|help|lunch|dinner|food|sleep|nothing|quick|more (?:time|details|information)|\d+ ?(?:minutes?|seconds?|mins?|days?)|(?:one|two|three|five|ten) (?:minutes?|seconds?|mins?|days?|more days?))\b)(?P<x>.+)", re.I)),
         ('When', re.compile(rf"\b(?:by|before|until|till|from|end of|after|on|in|for)(?: the)?(?: (?:next|this|coming|end of|first|second|last|week of))*(?: the)? {_DAY}\b(?: \d+)?|\b(?:by|before|until|till|from|after|on|around)(?: the)? \d{{1,2}}(?:(?:st|nd|rd|th)\b(?: of)?(?: {_DAY}\b)?| {_DAY}\b)|\b(?:in|within)(?: the next)? {_NUM}(?: (?:to|or) {_NUM})? (?:days?|weeks?|months?)\b|\b{_DAY} (?:ke pehle|se pehle|tak|munche)\b|\bnext {_DAY}\b|\bthis (?:week|weekend|month)\b(?! (?:is|was|has)\b)|\b(?:day after )?tomorrow\b|\bas (?:soon|early) as possible\b|\basap\b|\b(?:very |quite |really |bit )?urgent(?:ly)?\b", re.I)),
         ('Decides', re.compile(rf"{_ASK} (?P<x>{_MY} (?:\w+ )?{_WHO})\b|\b{_MY} {_WHO}(?= (?:has to |have to |needs? to |will )?(?:decide|approve|take (?:the |all |such |these )*(?:final )?(?:call|decision))s?\b)|\b{_MY} {_WHO}(?= takes (?:the |all |such |these )*(?:final )?(?:calls?|decisions?)\b)|\bi (?:will |can )?(?:decide|take the (?:final )?(?:decision|call)) (?:myself|alone|on my own)\b|\b(?:it'?s|it is) (?:only |all )?my (?:decision|call)\b", re.I)),
         ('Next', re.compile(rf"\b(?P<x>(?:send|share|mail|e-?mail|whatsapp|forward)(?: (?:me|us|it|over|the|your|a|an|some|all|also|first))* (?:details?|proposal|quote|quotation|pdf|deck|portfolio|information|info|brochure|profile|samples?|presentation|everything|rate card|price list|links?|contract|agreement|invoice|plan|script|mail|e-?mail|message|on whatsapp|by e?-?mail)\b.*|(?:call|ring|ping|message|text|contact) (?:me|us)\b(?! (?:if|when|a)\b).*(?:tomorrow|today|morning|evening|afternoon|{_DAY}|o'?clock|\d ?[ap]m|later)\b.*|(?:let'?s|let us|we can|we will|we'll|shall we) (?:meet|talk|speak|connect|call|discuss|catch up)\b.*(?:tomorrow|today|morning|evening|{_DAY}|again|o'?clock|\d ?[ap]m)\b.*|(?:get back|revert|come back|confirm|let you know|decide|call you)(?: to you)? (?:by|on|before|tomorrow|today|next|in|after|within) .+)", re.I))]
NO = re.compile(r"\bnot(?: \w+)? ?$", re.I)     # "not two lakhs" is no budget, "not more than two lakhs" is one
DEAR = re.compile(r"\b(?:expensive|costly|too (?:much|high)|a lot of money)\b", re.I)     # nor is a sum that is too much for them
# Words before it that make it something else: their turnover, a telephone number, films that are there already, a day in the past
ELSE = {k: re.compile(rf"\b(?:{v})\b[^.,?!]{{0,18}}$", re.I) for k, v in {'Budget': 'agency|agencies|studio|freelancer|others|else|they (?:are|ask|charge|take|quoted)|turnover|revenue|sales|rent|salary|salaries|profit|loan|number|code|we did|we made|earn', 'Wants': 'saw|seen|watched|posted|made|did|done|shot|liked|tried|first|last|those|these', 'When': 'opened|started|launched|founded|began|moved|was|were|did|exams?|leave|holidays?|trip|wedding|went|sick|party|he|she', 'Where': 'saw|seen|found|watched|follow|following|followers|came across|noticed|liked|looked|check|checked|contact|message'}.items()}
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
        w = [n[0] for n in notes]; i = w.index('When') if w.count('When') > 1 else next((w.index(x) for x in ('Style', 'Needs', 'Where', 'Audience', 'Business', 'Language', 'Length', 'Next', 'When', 'Problem', 'Wants', 'Budget') if x in w[:-1]), 0); notes = notes[:i] + notes[i + 1:]
    return notes


_Q = r"(?:what|how|when|where|which|who|whom|whose|why|can (?:you|we|i|it)|could (?:you|we|i|it)|would (?:you|it)|will (?:you|it|there|this|that)|do (?:you|we|i|they)|does|did (?:you|they)|are (?:you|there|they|we)|is (?:it|this|that|there|the)|have you|has it|should (?:we|i)|shall (?:we|i)|am i|kya|kitn[aei]|kab|kaise|kaun|kahan|kyon|eshtu|yaaru|yavaga|hege|enu)"
ASKED = re.compile(rf"^(?:(?:and|so|but|okay|ok|yeah|yes|hmm|um|uh|then|also|now|see|sir|well|hi|hello|just|first|one more thing|tell me|let me ask|i want to (?:ask|know)|i wanted to (?:ask|know)|may i ask|like)\b[ ,]*)*{_Q}\b(?! (?:we|i)(?:'re| are|'m| am)? (?:need|want|have|like|look|do is)| (?:we|i|they|people|customers) (?:opened|started|launched)| (?:matters|is important))", re.I)
def stated(text):
    """What of it is said, not asked. "We have 15k, what can you do for that?" leaves "We have 15k"."""
    out = []
    for s in re.split(r"(?<!\brs)(?<!\bno)(?<=[.?!;]) +", text.strip(), flags=re.I):
        parts, asks, keep = re.split(r"(, (?!\d)| (?=(?:but|because|and) (?:we|i|our|my|it|what|how|can|will|do|when|who|is)\b))", s), False, []
        for i in range(0, len(parts), 2):
            p = parts[i]; asks = bool(ASKED.search(p)) or asks and not re.match(r"(?:but |because |and )?(?:we|i|our|my|it|the budget|budget)\b", p, re.I)
            if not asks: keep.append((parts[i - 1] if keep else '') + p)
        if s.endswith('?') and len(keep) == len(parts) // 2 + 1: continue     # "15k is okay?" asks without any such word
        if keep: out.append(''.join(keep).strip(' ,'))
    return ' '.join(out)


def notes(sentence):
    """What of one sentence is worth a note: (word for it, their words with the detail that matters). Nothing from a question."""
    out, said = [], stated(sentence); has = lambda *w: any(a in w for a, _ in out)
    for word, what in FACTS if said else ():
        found = [m for m in what.finditer(said) if not (word in ELSE and ELSE[word].search(said, 0, m.start()) or word == 'Budget' and NO.search(said, 0, m.start()))]
        if not found or word == 'Budget' and DEAR.search(said) and 'budget' not in said.lower(): continue
        m = found[-1 if word == 'Budget' else 0]     # "two lakhs, no, two and a half lakhs"
        part = next((m[g] for g in 'xy' if g in what.groupindex and m[g]), m[0]); before, after = said[:m.start()], said[m.end():]
        if word == 'Wants': text = short(', '.join(m[0] for m in found[:3]), 12)
        elif word == 'Worry': text = ' '.join(re.split(r'[.?!;]', part)[0].split()[:14])     # here the part behind "but" is what matters
        else: text = short(part, 12)
        if word == 'Budget':     # how fixed it is matters as much as the number
            text = re.sub(rf"^(?:(?:so|um|uh|yeah|okay|maybe|like|see|sir)\b[ ,]*)+|^{_LESS} |^up to ", '', text, flags=re.I)
            if re.search(rf"\b{_LESS}(?: (?:rs\.?|₹|like|say|about|around))*\W*$", before, re.I) or re.match(rf"{_LESS} ", part, re.I) or re.match(r"(?: rupees)?,? (?:is (?:the |my |our )?(?:max(?:imum)?|upper limit)|max(?:imum)?|at most|or less|tops|only|and? not more|not more|nothing more|ke andar|se zyada nah?in?)\b", after, re.I) or re.search(r"\b(?:can'?t|cannot|can not|won'?t|not) (?:go|do|spend|pay|give|cross)\b[^.?!]{0,24}\b(?:above|beyond|over|more|higher|cross)\b(?: than)?(?: that| this)?", said, re.I): text += ', at most'
            elif re.search(rf"\b{_LEAST}\W*$", before, re.I) or re.match(r",? (?:or more|and above|plus)\b", after, re.I): text += ', at least'
            if re.search(r"\b(?:in total|all inclusive|including (?:everything|gst|tax)|everything included)\b", said, re.I): text += ', everything included'
            elif re.search(r"\b(?:can (?:increase|stretch|go (?:a (?:bit|little) )?(?:up|higher)\b(?! to\b))|flexible|little (?:more|extra) (?:is )?(?:okay|possible|fine))\b", said, re.I) and 'at most' not in text: text += ', a little more is possible'
        if word == 'Video':     # with a number of films that stands there already, only what they are for is new
            wide = re.search(r"\b(?:for|about|to show|showing|to promote|to launch|to explain|that shows?) (?!(?:\d|" + _PLAT + r"|" + _NUM + r")\b)", text, re.I)
            if not wide and (has('Wants') or not re.match(_WANT, m[0], re.I)): continue
            text = re.sub(r"^(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) ", '', text, flags=re.I)
        if word == 'Length' and not (re.search(r"\b(?:videos?|reels?|films?|ads?|long|length|duration|each|versions?|clips?|content|should be|maximum|max|not more|crisp|short|it)\b", said, re.I) or re.fullmatch(r"\W*(?:(?:uh|um|so|yeah|okay|maybe|like|just|something)\b[ ,]*)*", before + after, re.I)): continue     # "give me two minutes" is no length of a film
        if word == 'Needs' and has('Wants', 'Video', 'Goal', 'Budget', 'Length', 'Language', 'Style') or word == 'Goal' and has('Video') and part in m.string and len(part.split()) < 3: continue
        if word == 'When' and re.search(rf"\b(?:call|send|share|mail|get back|revert|meet|talk|speak|let you know|decide|confirm|connect|discuss|come back)\b[^.?!]*$", before, re.I): continue     # that is the day of the next step, not of the film
        if word == 'Problem' and re.match(r"(?:not )?(?:hear|able to hear|see you)", text, re.I): continue
        if len(text) > 2: out.append((word, re.sub(r'\b(?:me|us)\b', 'them', re.sub(r'\b(?:my|our)\b', 'their', text, flags=re.I)) if word in ('Next', 'Worry', 'Problem') else re.sub(r'\b(?:my|our)\b', 'their', text, flags=re.I)))
    return out


ONES = dict(zip('one two three four five six seven eight nine ten'.split(), '1 2 3 4 5 6 7 8 9 10'.split())); _ONE = '|'.join(ONES)
# The ears for a call know Indian English, but not every word that is said here. These they write wrong again and again.
MISHEARD = [(re.compile(a, re.I), b) for a, b in (
    (r"\b(you|we|i|they|do|is|are|can|will|to|for|the|a|an|and|of|in|it|my|our|your|need|want|have)(?: \1\b)+", r'\1'),     # "how much do you you charge"
    (rf"\b({_ONE})\.(\d)\b", lambda m: f'{ONES[m[1].lower()]}.{m[2]}'), (rf"\b(half an?|half|\d+(?:\.\d+)?|{_ONE}) (?:lag|lack|lac|lagh)\b(?! (?:of|in|time|behind|between))", r'\1 lakh'), (rf"\b(\d+(?:\.\d+)?|{_ONE}) (?:blacks|laxs)\b", r'\1 lakhs'),
    (r"\blax\b(?= (?:per|a|for|every|each|only|total|budget)\b|[.,?!]|$)", 'lakhs'), (r"\b(half|\d+|one|two|three|four|five|six|seven|eight|nine|ten|few|some) (?:lax|lacks|lags)\b", r'\1 lakhs'),
    (r"\b(after|before|by|until|till|around|for) the valley\b", r'\1 Diwali'),
    (r"\b(?<!\byou )(?<!\bwhat we )(need|want|make|do|get|give us|give me|take|about|around|only|at least|minimum) for ((?:short |long |small )?(?:reels?|videos?|films?|ads?|posts?|shorts?))\b", r'\1 four \2'),
    (r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|few|some|more) (?:(?:reals?|rails)(?= (?:per|a|every|each|for|and)\b)|(?:wheels|deals)(?= (?:per|a|every|each) (?:week|month)\b))", r'\1 reels'),
    (r"\b(\d{1,3}) (?:key|kay|kk)\b(?= (?:per|a|for|every|each|only|total|max|maximum|is|rupees|budget|to|or)\b|[.,?!]|$)", r'\1k'))]     # "15 key" is 15k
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
THROUGH = 1.8     # after so many seconds without a sound the answer to a sentence comes that Claude takes for the last one
up = lambda: time.clock_gettime(time.CLOCK_UPTIME_RAW)
EMPTY = set('okay ok hmm hm mm mhm uh um ah oh right yeah haan ha acha achha accha hello hi hey so and well sir madam bro'.split())     # with nothing but these somebody has said nothing yet
# After these words more is coming, also with a full stop behind them, because the ears set one at every breath. After the second ones only without it
GOES_ON = re.compile(r"\b(?:can|could|would|should|will|shall|may|might|must|do|does|did|am|been|being|get|make|take|give|let|going|gonna|wanna|very|really|quite|into|onto|through|over|under|as|while|although|though|whether|which|whose|who|where|when|what|how|why|it'?s|that'?s|there'?s|we'?re|they'?re|i'?m|you'?re|some|any|another|each|both|either|even|also|then|um+|uh+|er+m?|hmm+|aur|lekin|par|kyu+nki|matlab|toh?|ki|ka|ke|agar|jaise|mattu|aa?dre|andre|yaakandre)[.,]?$", re.I)
MAYBE = re.compile(r"\b(?:this|that|these|those|more|one|first|second|well|now|something|like|you know|i mean|basically|actually|usually|no|yes|he|she|it)$", re.I)
CUT = re.compile(r"\b(?:a|an|the|my|our|your|their|and|or|but|because|if|per|every|of|with|from)\?$", re.I)
def pause(text):
    """For how many seconds it has to be quiet until whoever said this has finished. After a question that is soon. After "and", "because" or "I want" they only think, and nobody who listens would begin to speak there."""
    t = text.strip(' "”\'')
    if t.endswith('?') and not CUT.search(t): return 1.4
    if not t or t[-1] in ',;:-–—…?' or OPEN.search(t) or WHOLE.search(t) or len(t.split()) > 1 and GOES_ON.search(t) or t[-1] not in '.!' and MAYBE.search(t): return 3.6
    return 2 if t[-1] in '.!' and (len(t.split()) > 2 or re.search(r'\d ?(?:k|lakhs?|thousand|crores?|rupees|days?|weeks?|months?|seconds?|minutes?)\W$', t, re.I)) else 2.6     # "15k." is a whole answer
ONE = ('Decides', 'Length', 'Language', 'Where', 'Style', 'Audience', 'Goal', 'Business', 'Next')     # of these only the last one holds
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
        self.moved = self.turned = self.floor = self.rose = self.fell = self.before = self.spoken = -999; self.latest, self.voice, self.quiet, self.slack = '', False, 0, 0     # for finished(): when their words last changed, when they began this time, when its owner last said something real, when their voice last began and ended, when it began before that, when its owner was last heard, also in the middle of a sentence, their last words, whether a voice is there now, how long it was quiet before that voice, and how much longer than others this client thinks between two sentences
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
                if when > last and time.time() - when < 30: self.steps(who, text)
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
            self.changed = now; self.said.append((now, who, text)); self.steps(who, text)
            if who == 'them': self.saying = ''
            if who == 'me' or sure >= .62: self.hears(now, who, text, start)
            else: self.advise(now, text.replace(',', '')); self.ends(); self.theirs.append((now, text.replace(',', ''))); self.past = NEVER     # it hears single words there, with a comma behind each

    def catches(self, text):
        """What they are saying right now. The ears may still change it, but for advice it is enough, because there every second counts."""
        with self.pen:
            if self.own: self.saying = put_right(text); self.changed = time.time(); self.steps('them', self.saying); self.advise(self.changed, self.saying + '…')

    def mark(self, text=''):
        """A note that its owner wants. Without words of their own it is what the other side said last. Gives back what was noted."""
        with self.pen:
            text = ' '.join(text.split()[:14]) or short(self.saying or next((t for _, who, t in reversed(self.said) if who == 'them'), ''), 12)
            if text: self.notes = six([n for n in self.notes if n[1].lower() != text.lower()] + [('Note', text)]); self.news.append(('note', 'Note'))
            return text

    # ---- whether they have finished
    def sounds(self, on, ago=0):
        """A voice begins over there, or has ended `ago` seconds ago. That comes from the sound itself, and so before the words. A cough or a chair without any word is no voice."""
        now = up()
        with self.pen:
            if on and not self.voice: self.quiet = self.silent(); self.before, self.rose = self.rose, now
            elif self.voice and not on:
                if now - ago - self.rose > .4 or self.moved > self.rose: self.fell = now - ago
                else: self.rose = self.before
            self.voice = bool(on)

    def steps(self, who, text):
        """Who has the word. The pen is held already."""
        now = up()
        if who == 'me':
            if sum(w not in EMPTY for w in re.findall(r"[a-z0-9']+", text.lower())) > 2: self.floor = now; self.slack *= .85     # not for a "yeah, okay" while they speak
        elif re.findall(r'\w+', text.lower()) != re.findall(r'\w+', self.latest.lower()) or now - self.moved > 6:
            need = pause(self.latest); over = self.quiet - (min(need, THROUGH) if need < 3 else need); self.quiet = 0
            if 0 < over < 2.5 and max(self.floor, self.spoken) < self.moved: self.slack = min(.8, max(self.slack, over + .3))     # it looked like the end, but they only thought, and went on by themself. So from now on there is more time
            if now - self.moved > 6 or self.floor > self.moved: self.turned = now
            self.moved, self.latest = now, text
        else: self.latest = text     # the same words, now with a full stop

    def silent(self):
        """For how many seconds they have said nothing."""
        return up() - (self.fell if self.moved - self.fell < 2.4 else self.moved)

    def rests(self):
        """Whether they have stopped for a moment. Nobody knows yet whether that is the end. But Claude begins to think about it now, so its answer is there when it is, and when they go on nobody has seen it."""
        with self.pen:
            now = up(); still = now - self.moved
            if self.moved < 0 or self.floor > self.moved or still > 4: return True
            if self.voice or self.rose > self.moved and now - self.fell < 2.4: return False
            return still > (.5 if self.saying else .1) and self.silent() > (.4 if pause(self.latest) < 3 else 1.1)

    def finished(self, sees=None):
        """Whether the other side has said all that they wanted to say, as far as anybody can know that: it has been quiet for as long as their last words need, see pause(). `sees`: what Claude thinks, who understands them. True: they are in the middle of something. False: they are through."""
        with self.pen:
            now = up(); still, need = now - self.moved, pause(self.latest)
            if sees is False: need = min(need, THROUGH if need < 3 else 2.6)
            need = max(need + self.slack * (self.latest[-1:] != '?'), 3.8 if sees else 0)
            if self.moved < 0 or self.floor > self.moved or still > need + 2.5: return True     # its owner has the word already, or what still sounds there is only a fan or music, because no word came for so long
            if self.voice or self.rose > self.moved and now - self.fell < 2.4: return False     # they speak, or did, and the words of that are still on the way
            return still > (.5 if self.saying else .1) and self.silent() > need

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
        for word, text in notes(line):
            new = plain(text); old = next((n for n in self.notes if n[0] == word and (word in ONE or word == 'Budget' and (' per ' in n[1]) == (' per ' in text) or len(new & plain(n[1])) * 2 >= max(1, len(new)))), None)     # said once more, perhaps better
            if old and (old[1].lower() == text.lower() or (new <= plain(old[1]) if word in ('Budget', 'Wants', 'When', *ONE) else len(old[1]) >= len(text))): continue     # of a budget, a number and a day the last word counts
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
                w, self.line, self.speaks = self.line, None, False; self.call.sounds(False)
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
            self.speaks, self.spoke = bool(e.get('on')), time.time(); self.call.sounds(self.speaks, min(2, max(0, self.spoke - (e.get('t') or self.spoke))))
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
