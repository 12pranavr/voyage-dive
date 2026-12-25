import Testing
@testable import HandsCore

/// What the ears tell when somebody speaks, with the times that were measured with Apple's speech recognition on this Mac:
/// the words come 0.2 seconds after the voice, and once more as final a second after it.
private struct Room {
    var events: [(at: Double, e: [String: Any])] = [], place = 0.0
    /// Somebody says something at `t` for `long` seconds.
    mutating func say(_ text: String, at t: Double, long: Double = 0.4) {
        let end = t + long, from = place, to = from + long + 0.6
        events += [(t + 0.01, ["ev": "voice", "on": true, "t": t]), (end + 0.2, ["ev": "voice", "on": false, "t": end]),
                   (end + 0.21, ["ev": "words", "final": false, "from": from, "to": to, "text": " " + text]), (end + 1.1, ["ev": "words", "final": true, "from": from, "to": to + 1, "text": " " + text])]
        place = to + 1
    }
    /// The answer and when it was clear.
    func answer(to question: String = "Send it to Rohan 101?", asked: Double = 10, old: Double = -1, strict: Bool = false, until: Double = 70) -> (yes: Bool?, at: Double, strict: Bool) {
        var a = SpokenAnswer(asked: asked, question: question, old: old, strict: strict), left = events.sorted { $0.at < $1.at }, now = asked
        left.removeAll { $0.at < asked }     // the line to the ears opens with the question
        while now < until {
            while let n = left.first, n.at <= now { left.removeFirst(); if let yes = a.hear(n.e, now: n.at) { return (yes, n.at, a.strict) } }
            if let yes = a.hear(["ev": "loud", "v": 0.1], now: now) { return (yes, now, a.strict) }
            now += 0.045
        }
        return (nil, now, a.strict)
    }
}
private func heard(_ said: (String, Double)..., question: String = "Send it to Rohan 101?", strict: Bool = false) -> Bool? {
    var r = Room(); for (text, t) in said { r.say(text, at: t) }
    return r.answer(to: question, strict: strict).yes
}

@Test func aClearYesOrNoAnswers() {
    for yes in ["yes", "Yes.", "yeah", "yep", "yes yes", "yes please", "okay yes", "yeah sure", "yes, send it", "send it", "yes send", "okay send it", "yes, you can send it", "do it", "go ahead", "yes go ahead", "Jarvis, yes", "yes Jarvis", "yes, send it now", "yes send the photo", "yes, send it to Rohan", "Haan"] {
        #expect(heard((yes, 12)) == true, "\(yes)")
    }
    for no in ["no", "No.", "nope", "no, don't send it", "don’t send it", "cancel", "stop", "never mind", "no, the other one", "okay no", "not now", "Jarvis no"] {
        #expect(heard((no, 12)) == false, "\(no)")
    }
}
@Test func everythingElseIsNoAnswer() {
    for talk in ["okay", "hmm", "understood", "I think yes", "yes I told him that yesterday", "yes it is", "yeah so tomorrow we shoot at nine", "send it to Vikram", "yes, send it to Vikram", "yes, delete it", "delete it", "what is that", "right", "is it done", "yes but change the text first", "hey Claude", "yes man I know"] {
        #expect(heard((talk, 12)) == nil, "\(talk)")
    }
    #expect(heard(("yes, send it", 12), question: "Delete it in Finder?") == nil)
    #expect(heard(("yes, delete it", 12), question: "Delete it in Finder?") == true)
    #expect(heard(("throw it away", 12), question: "Drag “Old draft” to “Trash”?") == true)
    #expect(heard(("yes, post it", 12), question: "Post it on linkedin.com?") == true)
}
@Test func itAnswersFast() {
    var r = Room(); r.say("yes", at: 12)
    #expect(r.answer().at < 13.1)     // the voice ends at 12.4
    r = Room(); r.say("yes, send it", at: 12, long: 0.8)
    #expect(r.answer().at < 13.25)     // ends at 12.8, and the words are there at 13.0
}
@Test func whatWasSaidBeforeTheQuestionDoesNotCount() {
    // Said before it, written down after it.
    #expect(heard(("yes, send it", 9.4)) == nil)
    #expect(heard(("yes, send it", 9.9)) == nil)
    // Somebody who is already speaking when the question comes.
    var r = Room(); r.say("so I told them we send it on Monday and then yes", at: 8, long: 4)
    #expect(r.answer().yes == nil)
    // The end of the wish comes late and spoils nothing.
    #expect(heard(("send that motorcycle photo to Rohan", 9.2), ("yes", 12)) == true)
    #expect(heard(("send that motorcycle photo to Rohan", 9.2), ("yes", 11.2)) == true)
    // Words up to here were acted on already.
    r = Room(); r.say("yes, send it", at: 12)
    #expect(r.answer(old: 50).yes == nil)
}
@Test func besideAnotherTalkItHasToSayWhat() {
    #expect(heard(("yes", 12), strict: true) == nil)
    #expect(heard(("go ahead", 12), strict: true) == nil)
    #expect(heard(("okay yes do it", 12), strict: true) == nil)
    #expect(heard(("yes, send it", 12), strict: true) == true)
    #expect(heard(("send it", 12), strict: true) == true)
    #expect(heard(("Jarvis, yes", 12), strict: true) == true)
    #expect(heard(("no", 12), strict: true) == false)
    #expect(heard(("no I will call you back in an hour", 12), strict: true) == nil)
    // Another sentence after the question means that they talk with somebody.
    #expect(heard(("hey Claude did you see that", 12), ("yes", 16)) == nil)
    #expect(heard(("hey Claude did you see that", 12), ("yes", 16), ("yes, send it", 19)) == true)
    // The same when the question was left waiting.
    #expect(heard(("yes", 35)) == nil)
    #expect(heard(("yes, send it", 35)) == true)
    #expect(heard(("okay", 12), ("yes", 15)) == true)
}
@Test func aPauseInASentenceIsNotItsEnd() {
    var r = Room(); r.say("yes", at: 12)
    // "Yes", a short breath, "but change the text first".
    r.events = r.events.filter { $0.at < 12.7 } + [(12.9, ["ev": "voice", "on": true, "t": 12.89]), (14.2, ["ev": "voice", "on": false, "t": 14]), (14.21, ["ev": "words", "final": false, "from": 0.0, "to": 3.0, "text": " yes but change the text first"])]
    #expect(r.answer().yes == nil)
}
@Test func aRecordingIsNobodysAnswer() {
    var r = Room(); r.events.append((11, ["ev": "ears", "on": true])); r.say("yes", at: 12)
    #expect(r.answer().yes == nil)
    r.events.append((15, ["ev": "ears", "on": true, "rate": 48000.0])); r.say("yes", at: 17)
    #expect(r.answer().yes == true)
}
@Test func whatToSayWhenYesIsNotEnough() {
    #expect(SpokenAnswer.full("Send it to Rohan 101?") == "yes, send it")
    #expect(SpokenAnswer.full("Post it on linkedin.com?") == "yes, post it")
    #expect(SpokenAnswer.full("Delete it in Finder?") == "yes, delete it")
    #expect(SpokenAnswer.full("Drag “Old draft” to “Trash”?") == "yes, delete it")
    #expect(SpokenAnswer.full("Click “Leave group” in WhatsApp?") == "yes, leave")
    #expect(SpokenAnswer.full("Click a button with no name?") == "yes, click it")
    #expect(SpokenAnswer.full("Press space?") == "yes, press it")
}
