# Launch plan: The Lamplit Library

*Old books, told whole, in plain English.*

Each video takes one ancient text and tells it from the first line to the last, in a calm human voice, with the original writing on screen. People watch it to finally understand a book everyone talks about. Some will leave it on in the evening, and English learners can read along.

"The Lamplit Library" is a working name. I found no channel or podcast using it, but check the handle on YouTube before you fall in love with it.

## Do these today

These are the steps that can quietly cost you days.

1. **Create the channel and verify your phone number.** Without it you can't upload anything over 15 minutes or use your own thumbnails.
2. **Verify your ID (or do the video check)** in YouTube Studio under Settings > Channel > Feature eligibility. You need "advanced features" to be monetized. The check usually takes about 24 hours. The other route, building history, takes about two months.
3. **Turn on 2-Step Verification** for the Google account.
4. **Check whether you already have an AdSense account.** Linking an existing one is quick. A new one can take several days and sometimes 2 to 3 weeks. The account holder must be 18 or over; if you're younger, a parent or guardian's account is used.
5. **In Studio, open Earn and press "Get notified"**, so you can apply the hour you qualify.
6. **Set the channel to "not made for kids"** and the language to English.

**Channel description to paste:**

> Everybody quotes the old books. Almost nobody has read them. Here they are, told from the first line to the last, in plain English, with the original text on screen and the chapter numbers, so you can check. Researched and read by a real person, with sources under every video. The full words are on screen, so it also works for English practice. New book every few days.

## The first 21 days

Episode 1 goes out Sunday 27 December. Ten videos by 16 January.

| # | Date | Title | Thumbnail words | Look | Why this one |
|---|---|---|---|---|---|
| 1 | Sun 27 Dec | The Book of Enoch in Plain English (All 108 Chapters, First Line to Last) | ENOCH / the whole book | oak | Best-proven opener. New channel Scrolls & Sagas got 907,000 views with it as its first long video; others got 23,000 to 107,000 |
| 2 | Wed 30 Dec | Babylon's New Year Instructions: Slap the King Until He Cries | SLAP THE KING | lapis | Timely, true and strange. Deep Past's Babylon videos got 55,000 to 610,000 |
| 3 | Fri 1 Jan | The Epic of Gilgamesh: The King Who Went Looking for a Way Not to Die | GILGAMESH / the whole story | sand | 1.37M views for Deep Dive History |
| 4 | Sun 3 Jan | The Book of Giants, the Dead Sea Scroll Told by the Monsters | THE GIANTS SPEAK | ember | 94,000 and 24,000 for The Bedside Historian; natural follow-up to Enoch |
| 5 | Tue 5 Jan | The Flood Story That's Older Than Noah's, Told in Full | BEFORE NOAH | reed | Deep Past's best video (610,000) was on what came before the Bible |
| 6 | Thu 7 Jan | What the Sumerians Said Happens After You Die | THE HOUSE OF DUST | ash | 123,000 for Deep Past on the same question |
| 7 | Sat 9 Jan | A Computer Read a Burnt Scroll. This Is What It Says | IT CAN BE READ | oak | Real 2026 news (Herculaneum), and the honest answer to all the "AI translated" fakes. Untested, and I still have to research what the scroll says, so treat it as an experiment |
| 8 | Mon 11 Jan | The King Who Interviewed Demons: The Testament of Solomon | 36 DEMONS | lapis | 88,000 for The Bedside Historian on the books of Solomon |
| 9 | Wed 13 Jan | After Eden: The Lost Book of What Adam and Eve Did Next | AFTER EDEN | sand | 119,000 and 274,000 for Scrolls & Sagas on the lost Genesis books |
| 10 | Sat 16 Jan | Your First Night in the Egyptian Afterlife, Hour by Hour | THE FIRST NIGHT | reed | Egypt is a steady draw, and a different world from the first nine |

Next in line, chosen by what viewers ask for in the comments:

- **Ibn Fadlan's report on the Vikings (922 AD)** and **the travels of Ibn Battuta.** Islamic stories were the friendliest topic to newcomers in the data: 8 of the 12 successful channels there started since July.
- **Ramayana** (238,000 for Deep Dive History), **Shahnameh, Popol Vuh, Sundiata, Beowulf.** For the *Shahnameh* and *Popol Vuh* I found only single episodes, a lecture series and an old audiobook.

**The title rule:** a famous book gets a promise to tell all of it. A lesser-known one leads with the strangest true thing inside. Plain retellings of obscure myths are where channels in this niche stall.

The titles are deliberately different shapes, and none of them ends in a question (those did about 18% worse than average in a study of 4 million uploads). In the November 2026 enforcement wave, titles built from one formula were the most common reason channels lost their ads.

## How we split the work

| Step | Who | Time for you |
|---|---|---|
| Research, script, sources | Me | Read it once, change anything that doesn't sound like you |
| Voice | **You** | About 1.5 hours per episode, one section at a time |
| Video, read-along pages, map, thumbnail | Me, with `studio/build.py` | None |
| A 10-second phone clip: your lamp, your desk, your hands turning a page | **You**, once, then a new one every few episodes | 10 minutes |
| Old paintings and engravings (optional, helps a lot) | You download, the builder places them | 20 minutes |
| Upload, title, description, chapters | You, with text I write | 15 minutes |

**Recording well with just a phone:** a small room with a bed, curtains and clothes. Phone 20 cm from your mouth, a little to the side. Read slower than feels natural. When you slip, pause and say the sentence again.

**Your own voice matters more than a perfect one.** The most repeated complaint I found from history viewers this month is that everything is AI. An AI voice is allowed, but it puts you in the pile YouTube is reviewing hardest.

**Where to find old pictures that are free to use:** Wikimedia Commons, the Met Museum's Open Access pages and the Rijksmuseum. For Enoch, look for Gustave Doré's *The Deluge*, William Blake's *Behemoth and Leviathan*, John Martin's *The Deluge*, and Gerard Hoet's *God Took Enoch*. Check that each page says "public domain", then save them as `studio/pictures/05-deluge.jpg`, where 05 is the section number.

## What to do with the numbers

Most breakouts show themselves within about 3 days, and most of the rest within 7.

| What you see | What to do |
|---|---|
| Under 3% click-through after about 2,000 impressions | Change the thumbnail and title the same day |
| Half the viewers gone before 1 minute | Shorten the opening on the next one. Start inside the story |
| A video passes 10,000 views, or runs 5 times faster than the others | Make its closest neighbours next: Enoch, then Giants, then Adam and Eve. Gilgamesh, then the flood, then the afterlife |
| Six videos out and none above 1,000 views (about 7 January) | Keep the stories, change the shelf: release slower "Learn English with ancient stories" editions. That audience subscribes at the best rate I measured |
| Ten videos out and none above 5,000 | Stop and switch to the runner-up niche in the report. Don't grind |

**The numbers that count:** in this niche 1,000 subscribers has cost roughly 80,000 to 230,000 views. Watch hours are the easy part. A typical 45 to 60 minute video is watched for 10 to 12 minutes, so 4,000 hours takes about 20,500 to 23,500 real views, and the new 8,000-hour bar about 41,000 to 47,000.

Trust the Earn tab, not the public view count. Since August, public views count from the first frame and run well above the views YouTube uses for monetization.

## Staying approvable

About half of faceless history channels get monetized, so treat every upload as part of your application. The reviewer looks at your newest videos, your most-viewed ones, your titles, your thumbnails and your About page.

- **Show there's a person.** Open with your own lamp and desk, speak in your own voice, and say in the description that you researched and read it.
- Every episode is a different book, a different place, a different kind of title and a different look. One hand-made, human-voiced channel was reportedly cut for using the same colours, glowing maps and text boxes in every video.
- **Never title anything "Fall asleep to..."** That exact formula has cost a big channel its ads.
- Leave mid-roll ads off at first, even after approval. Loud breaks are the top complaint about calm videos.
- Retell in your own words. Quote only from old, public-domain translations, and name the translator on screen.
- Put your sources in every description.
- Never claim a secret discovery. Being the channel that doesn't do that is the whole point.
- No bought views, no sub-for-sub, no re-used clips.
- Apply the hour you cross both numbers. A first rejection means a 30-day wait.
