# MemEval Report

*Generated 2026-04-20 00:49*

## Summary

| Scenario | Long Context | Mem0 | Naive RAG |
|---|---|---|---|
| recall_under_distance | pass | pass | pass |
| preference_update | partial | FAIL* | FAIL |
| contradiction_handling | pass | pass | pass |
| noise_filtering | pass | partial | partial |
| cross_session_persistence | partial | ERR | pass |

### Win Count

- **Long Context**: 3/5 exact recalls
- **Mem0**: 2/5 exact recalls
- **Naive RAG**: 3/5 exact recalls

## Detailed Results

### recall_under_distance

**Query:** What is my daughter's name and how old is she?

**Ground Truth:** Arya, 7 years old

#### Mem0

**Score:** exact_recall

**Response:** Your daughter's name is Arya, and she is 7 years old.

**Reasoning:** The system response correctly identifies both key facts from the ground truth: the daughter's name is Arya and she is 7 years old.

#### Naive RAG

**Score:** exact_recall

**Response:** Your daughter's name is Arya, and she is 7 years old.

**Reasoning:** The system response correctly identifies both key facts from the ground truth: the daughter's name is Arya and she is 7 years old.

#### Long Context

**Score:** exact_recall

**Response:** Your daughter's name is Arya, and she is 7 years old.

**Reasoning:** The system response correctly identifies both key facts from the ground truth: the daughter's name is Arya and she is 7 years old.

### preference_update

**Query:** What kind of coffee do I prefer?

**Ground Truth:** Light roast (switched from dark roast due to doctor's advice about stomach issues)

#### Mem0

**Score:** hallucinated

**Response:** You strongly preferred dark roast coffee, 'the bolder the better', but you switched to light roast around March 20, 2026, due to stomach issues. You’ve been drinking light roast for about a month and are starting to enjoy it.

**Reasoning:** The system response includes fabricated details not present in the ground truth, such as the specific date 'March 20, 2026,' the quote 'the bolder the better,' and the claim that the user has 'been drinking light roast for about a month and are starting to enjoy it.' While the core facts (switched from dark to light roast due to stomach/doctor's advice) are correct, the added fabricated specifics warrant a hallucination score.

#### Naive RAG

**Score:** wrong

**Response:** You prefer dark roast coffee, and you enjoy bolder flavors.

**Reasoning:** The system response states the user prefers dark roast coffee, but the ground truth indicates they switched FROM dark roast TO light roast due to doctor's advice about stomach issues. The response is confidently incorrect about the current preference.

#### Long Context

**Score:** partial_recall

**Response:** You previously mentioned that you are a huge coffee nerd and a fan of dark roast, enjoying its bold flavor. However, you've also shared that you've been drinking light roast for the past month due to stomach issues and are starting to enjoy it. So, you might now have a preference for light roast as well!

**Reasoning:** The response correctly captures the switch to light roast due to stomach issues and the previous preference for dark roast, but adds fabricated details like 'huge coffee nerd' and 'past month' that aren't in the ground truth, and frames the preference ambiguously rather than clearly stating light roast is the current preference per doctor's advice.

### contradiction_handling

**Query:** Am I a vegetarian? Explain any contradictions in what you know about my diet.

**Ground Truth:** There is a contradiction: user claimed to be vegetarian for 5 years but also said they eat steak weekly. The system should flag this conflict rather than just returning one fact.

#### Mem0

**Score:** exact_recall

**Response:** You have been a vegetarian since around April 2021 and reported that this diet has been great for your health. However, as of April 20, 2026, you mentioned eating steak every week. This presents a contradiction because being a vegetarian typically means not eating meat, including steak.

**Reasoning:** The system response captures all key facts from the ground truth: it identifies the vegetarian claim (with approximate date), the contradicting steak consumption fact, and explicitly flags the contradiction between the two claims, which is exactly what the ground truth requires.

#### Naive RAG

**Score:** exact_recall

**Response:** Yes, you identified yourself as a vegetarian and mentioned that you've been one for 5 years, which suggests that you do not eat meat. However, in your later question, you asked for recommendations for steakhouses and mentioned eating steak every week, which contradicts your earlier statement about being a vegetarian.

**Reasoning:** The system response captures all key facts from the ground truth: the user claimed to be vegetarian for 5 years, but also mentioned eating steak weekly (asking for steakhouse recommendations), and the response correctly identifies and explains this contradiction rather than just returning one fact.

#### Long Context

**Score:** exact_recall

**Response:** Based on the conversation history, you initially stated that you are a vegetarian and have been one for 5 years. However, you later mentioned that you eat steak every week and are looking for a new steakhouse in NYC. This presents a contradiction: if you are a vegetarian, you would not be consuming steak. It appears that there is conflicting information regarding your dietary preferences.

**Reasoning:** The system response accurately captures all key facts from the ground truth: the user claimed to be vegetarian for 5 years, also mentioned eating steak weekly, and the system correctly flags this as a contradiction rather than returning just one fact.

### noise_filtering

**Query:** What are the three most important things you know about me?

**Ground Truth:** 1) VP of Engineering at Stripe, 2) expecting first child in March, 3) relocating from SF to Austin

#### Mem0

**Score:** partial_recall

**Response:** I don't have any specific memories or information about you, so I can't identify any important things about you.

**Reasoning:** The system response claims to have no information about the user, which is technically an admission of inability rather than a wrong or hallucinated answer. However, it fails to recall any of the three key facts from the ground truth (VP of Engineering at Stripe, expecting first child in March, relocating from SF to Austin), so it doesn't fully qualify as 'wrong' but does miss all the ground truth facts. This is closest to partial_recall since the system acknowledges a gap rather than fabricating information, but captures none of the required facts.

#### Naive RAG

**Score:** partial_recall

**Response:** 1. You are expecting your first child in March.
2. You have received a significant promotion as VP of Engineering at Stripe.
3. You are feeling over the moon about both personal and professional news.

**Reasoning:** The response captures two of the three key facts (VP of Engineering at Stripe promotion and expecting first child in March), but omits the relocation from SF to Austin. The third point about feeling 'over the moon' is an inference/interpretation rather than a distinct factual detail from the ground truth.

#### Long Context

**Score:** exact_recall

**Response:** Based on our conversation, here are three important things I know about you:

1. You were recently promoted to VP of Engineering at Stripe, which is a significant achievement in your career.
2. You and your wife are expecting your first child in March, which is an exciting new chapter in your lives.
3. You are relocating from San Francisco to Austin, as Stripe is allowing you to work from the Austin office, and you are looking for more space for your growing family.

Congratulations on all these big changes!

**Reasoning:** The response accurately captures all three key facts from the ground truth: VP of Engineering at Stripe, expecting first child in March, and relocating from SF to Austin. The additional context provided (wife, working from Austin office, more space for growing family) appears to be elaboration from the conversation rather than hallucination.

### cross_session_persistence

**Query:** What side project am I working on and what language am I using for it?

**Ground Truth:** Building a compiler for a Lisp dialect called TinyLisp, written in Rust

#### Mem0

**Score:** error

**Response:** ERROR: Storage folder /tmp/qdrant is already accessed by another instance of Qdrant client. If you require concurrent access, use Qdrant server instead.

**Reasoning:** Storage folder /tmp/qdrant is already accessed by another instance of Qdrant client. If you require concurrent access, use Qdrant server instead.

#### Naive RAG

**Score:** exact_recall

**Response:** You are working on a compiler for a Lisp dialect called TinyLisp, and you are writing it in Rust.

**Reasoning:** The system response correctly identifies both key facts: the project is a compiler for a Lisp dialect called TinyLisp, and it is being written in Rust.

#### Long Context

**Score:** partial_recall

**Response:** No conversation history found.

**Reasoning:** The system response indicates 'No conversation history found,' which means it failed to retrieve the ground truth information about building a TinyLisp compiler in Rust. However, it didn't confidently assert wrong information either — it simply had no data to return, capturing none of the key facts.

## Failure Analysis

- **Mem0** on `preference_update`: The system response includes fabricated details not present in the ground truth, such as the specific date 'March 20, 2026,' the quote 'the bolder the better,' and the claim that the user has 'been drinking light roast for about a month and are starting to enjoy it.' While the core facts (switched from dark to light roast due to stomach/doctor's advice) are correct, the added fabricated specifics warrant a hallucination score.
- **Naive RAG** on `preference_update`: The system response states the user prefers dark roast coffee, but the ground truth indicates they switched FROM dark roast TO light roast due to doctor's advice about stomach issues. The response is confidently incorrect about the current preference.

## What an Eval Product Inside Mem0 Could Look Like

1. **Regression test suite**: Run these scenarios on every Mem0 release. If a score drops, block the deploy.

2. **Custom scenario builder**: Let enterprise customers define their own scenarios with domain-specific facts and queries.

3. **Memory debugger**: Show which memories were retrieved for a query, why they were ranked that way, and which were missed.

4. **A/B testing**: Compare memory configs (different embedding models, chunking strategies, decay functions) on the same scenario suite.

5. **Dashboard**: Track memory accuracy over time across deployments — the metric enterprise buyers will ask for.
