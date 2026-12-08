# Changelog

What's new in Derlin, newest first. The app shows this file in **Settings > What's new**, so write for users, not developers.

Version numbers are `MAJOR.MINOR.PATCH`: a new feature bumps MINOR (0.5.0 → 0.6.0), a fix bumps PATCH (0.6.0 → 0.6.1). MAJOR stays 0 until the app is "finished enough" for a 1.0.

Each entry is a heading `## <version> - <YYYY-MM-DD> - <short title>` followed by `- ` bullet lines.

## 0.50.0 - 2026-12-07 - Photo ID knows 181 breeds
- Photo ID now knows 181 of our 191 breeds, up from 114. New ones include the Greyhound, Dachshund, Jack Russell Terrier, Bulldog, Cocker Spaniel and Shiba Inu.
- Its guesses are better too: on test photos it hadn't seen, the right breed was in its top 3 about 95% of the time.
- Still to come: the Lurcher, Patterdale Terrier, American Bully and a few others, plus crosses.

## 0.49.1 - 2026-12-07 - Dog of the day tap fixed
- Tapping the Dog of the day now really jumps to the Life list and opens that breed's card.

## 0.49.0 - 2026-12-07 - Search as you type
- The Life list search now filters breeds as you type, with no need to press Enter.
- Tap the Dog of the day to jump to the Life list with that breed's card open.

## 0.48.1 - 2026-12-07 - Photos for the new breeds
- The 50 breeds added this week now have a photo and a face picture, instead of a sketched dog, on the life list, in breed profiles and in the lifer celebration.

## 0.48.0 - 2026-12-07 - A faster Social feed
- The Social feed now loads in one go instead of eight separate requests, so it opens faster.
- Tapping Like updates straight away without reloading the whole page.
- Fixed: dogs tagged in a post now show under it again.

## 0.47.0 - 2026-12-07 - 26 more breeds
- 26 more recognised breeds are on the life list, from Pharaoh Hound, Puli and Kooikerhondje to Neapolitan Mastiff, Beauceron and Hovawart. That makes 191 breeds to find.
- Each has a short intro, origin, temperament and a fun fact. Their photos are on the way, so for now they show a sketched dog.
- Four new Lifer badges (170, 180 and 190 breeds, plus one at 165), and the last Lifer and Purebred badges now ask for all 191. Photo ID can't recognise the new breeds yet, but you can pick them yourself.

## 0.46.1 - 2026-12-06 - Old address retired
- The old project-cerberus.streamlit.app address has been shut down. Derlin now lives only at app.derlin.app, and the privacy policy no longer mentions the old host.

## 0.46.0 - 2026-12-05 - A faster app
- Moving between tabs and tapping buttons is quicker: Derlin now remembers your sightings, dogs and lists for a few minutes instead of fetching them again on every tap, and anything you change shows straight away.
- Pages are much smaller to send to your phone, which helps most on mobile data.
- Settings > What's new shows the latest updates, with older ones a tap away.

## 0.45.1 - 2026-12-05 - Clearer email confirmation
- After creating an account, Derlin now says plainly that a confirmation link is on its way, to check spam or junk, and to use only the newest email.
- If you try to sign up again too soon, or sign in before confirming, you now get a clear explanation instead of a technical message.

## 0.45.0 - 2026-12-05 - 24 more UK breeds
- 24 breeds common in the UK are now on the life list, from Greyhound, Lurcher and Jack Russell Terrier to Patterdale Terrier, Bearded Collie, Pointer and American Bully. That makes 165 breeds to find.
- Each has a short intro, origin, temperament and a fun fact. Their photos are on the way, so for now they show a sketched dog.
- Two new Lifer badges (150 and 160 breeds), and the last Lifer and Purebred badges now ask for all 165. Photo ID can't recognise the new breeds yet, but you can pick them yourself.

## 0.44.0 - 2026-12-05 - More photo types
- Photos from iPhones (HEIC) and in AVIF, GIF, WebP and BMP now work when you add a photo, with the date and place still filled in where the photo has them.
- If a file isn't a photo we can read, Derlin now says the image type isn't supported instead of doing nothing.

## 0.43.2 - 2026-12-05 - Photo ID always gives a best guess
- Photo ID now always shows its best guess for a dog photo, even when it isn't sure. Weak guesses are labelled "Long shot".

## 0.43.1 - 2026-12-05 - Android photo picker
- On Android, **Add photo** now offers your gallery as well as the camera.

## 0.43.0 - 2026-12-04 - Dog of the day and iPhone spacing
- **Breed of the week** is now **Dog of the day**: a new featured breed every day on Spotted!.
- Daily badges replace Weekly badges: Daily spotter, Week of dogs (7 days), Monthly regular (30), Century hound (100) and Year of the dog (365).
- The logo no longer covers the top of page headings on iPhone.
- The bottom tab bar sits a little higher, clear of the iPhone's home bar.

## 0.42.1 - 2026-12-01 - Stats fix
- The nightly stats now count sightings logged without a "Where", so **Social > Stats** fills in properly.

## 0.42.0 - 2026-12-01 - Community stats
- **Stats** in Social: switch Social from **Feed** to **Stats** to see how the whole community is spotting. Sightings per week, the most spotted breeds in the last 30 days, the top breeds in each town and the rarest breeds anyone has spotted.
- The numbers are worked out every night from everyone who shares their sightings. They're counts only: nobody's name or exact spot is ever shown, a town only appears once 3 different members have spotted dogs there, and members under 18 are never counted in towns.
- The privacy policy explains how the stats are made.

## 0.41.2 - 2026-12-01 - Headings no longer cropped
- The handwritten headings (like "Spotted a dog?") were sometimes cut off along the top. They now have room, so nothing is clipped.

## 0.41.1 - 2026-12-01 - Gentler place lookups
- Place names suggested from your photo are now looked up at a polite pace, so the free map service Derlin uses (OpenStreetMap) never gets overloaded. You won't notice a difference.

## 0.41.0 - 2026-11-30 - Breed of the week, likes and comments
- **Breed of the week**: every Monday Derlin picks a breed to look out for. It's shown at the top of **Spotted!** with its photo. Spot it during the week to earn a **Weekly badge**, with more for spotting it in 4, 13, 26 and 52 different weeks (see them under **Profile > Badges > Weekly**).
- **Likes and comments** in Social: tap **Like** under a post, and open **Comments** to read or add one. You can comment while you're sharing your own sightings, and delete your own comments (or any on your post).
- Comments can be reported or blocked like posts. Blocked members' likes and comments are hidden from you, and posts that aren't shared never show likes or comments.

## 0.40.0 - 2026-11-28 - Delete your account, and block members
- **Delete your account** yourself in **Settings > Account**. Type DELETE to confirm, and your profile, sightings, photos and dogs are deleted straight away. No email needed.
- **Block a member** from the **Report or block** menu on their posts or dog pages. Their posts and dogs disappear for you, and they aren't told. You can unblock them in **Settings > Privacy**.
- The privacy policy and terms now explain both.

## 0.39.1 - 2026-11-28 - Rustic pencil icons
- Every icon in the app has been redrawn by hand to match the dachshund: freehand lines gone over twice, with a little pencil shading. You'll see them on the tab bar, your badges and around the app.

## 0.39.0 - 2026-11-27 - Derlin has a new home
- Derlin now lives at **app.derlin.app**. Bookmark it, or add it to your home screen again from there.
- You'll need to sign in once at the new address (and pick dark mode again if you use it). Your sightings, life list, badges, dogs and photos are all there, just as you left them.
- The old address keeps working for a few weeks, so nothing breaks in the meantime.

## 0.38.0 - 2026-11-27 - Report a post
- See something that shouldn't be there? Tap **Report** under someone's post in Social, or on a dog's profile page, and pick why: an inappropriate photo, not a dog, spam or something else.
- It disappears for you straight away, and we review every report. Nobody is told who reported them.

## 0.37.0 - 2026-11-27 - Private by default for under-18s
- New members are asked the year they were born. You need to be 13 or over to join.
- If you're under 18, your sightings start private: other members won't see them in Social until you choose to share them in Settings > Privacy.
- Already a member? Nothing changes for you.
- The privacy policy and terms explain what the birth year is used for.

## 0.36.1 - 2026-11-27 - Clearer privacy policy
- The privacy policy now says which details you must give (just an email address to sign in) and how Derlin uses what Google shares when you sign in with Google.

## 0.36.0 - 2026-11-27 - Say hello to Derlin
- The app has a proper name: **Derlin**. You'll see it on the sign-in screen, on your browser tab and in Settings > About.
- Nothing else changes: your account, sightings, life list and badges are all just where you left them, at the same web address for now.

## 0.35.0 - 2026-11-27 - Privacy policy and terms
- Read our **Privacy policy** and **Terms of use** in **Settings > Privacy and terms**, or at the bottom of the sign-in screen. They say, in plain English, what the app keeps about you, who can see it, which services help run it, and how to get a copy of your data or have your account deleted.

## 0.34.0 - 2026-11-27 - Dog profile pages
- Tap a tagged **@dog** on a post in Social (or on your own sightings in Profile) to open that dog's page: its photo, name, breed (crosses shown as **Breed A x Breed B**), owner and bio.
- The page lists every sighting the dog is tagged in, with a gallery of their photos. Tap a photo to see it bigger.
- **Find a dog** in Social now opens the dog's page, and each of your own dogs has a **See profile page** button.
- Only shared sightings show up: if a member has switched sharing off, their sightings and photos stay off the page.

## 0.33.1 - 2026-11-27 - Sharper drawings
- The dachshund logo, the app icon and every hand-drawn icon (tab bar, badges and the rest) are redrawn as crisp lines, so they look sharp on any screen instead of fuzzy.
- They still look pencil-drawn: each line is gone over twice, and the logo's ear and face have hand-drawn shading.
- The little logo at the top is bolder, so the dog is easy to make out.

## 0.33.0 - 2026-11-27 - Cross breed dogs
- When you add or edit one of your dogs, switch on **My dog is a cross breed** and pick its two breeds. It shows as **Breed A x Breed B** on your dog's profile.

## 0.32.2 - 2026-11-27 - Tabs in a new order
- The tabs at the bottom are now Spotted!, Social, Life list, Profile and Settings, with your life list right in the middle.

## 0.32.1 - 2026-11-27 - Even stat cards
- The **Lifers**, **Breeds** and **Spotted** cards at the top of your life list are now all the same size.

## 0.32.0 - 2026-11-27 - Tap a badge to see how to earn it
- Tap any badge to see what it's for and how to earn it.
- The **Crosses** badges also give a tip based on your own sightings, like "You've spotted a Pug x Shih Tzu: now spot a Shih Tzu." **Doodle collector** suggests popular Poodle crosses to look out for, like the Labradoodle and Cockapoo.

## 0.31.3 - 2026-11-27 - Even faster floating faces
- The dog faces for a new lifer now float up twice as fast again, in about two seconds.

## 0.31.2 - 2026-11-27 - Faster floating faces
- The dog faces that float up for a new lifer now rise twice as fast.

## 0.31.1 - 2026-11-27 - All badges in one place
- Each kind of badge now shows all its badges together, in order. The ones you've earned are in colour and the rest are grey, with no separate **Still to earn** list.

## 0.31.0 - 2026-11-27 - Three kinds of badge
- **Lifer badges** now count every lifer, crosses included, so spotting a new cross moves you up the badge ladder too.
- New **Purebred badges**: five rarer ones for spotting 10, 25, 50 and 100 verified breeds, and all 141. They have a plum ring so they stand out.
- New **Cross badges**, just for fun: **Matchmaker** for your first cross, **Doodle collector** for 3 different Poodle crosses, and **Family reunion** for spotting a cross and both of its parent breeds.
- The Badges section on your profile is easier to follow: pick Lifers, Purebreds or Crosses, see the next badge to earn with a progress bar, then the ones you have. The rest are tucked under **Still to earn**.
- On your life list, **Lifers** counts every breed and cross you've spotted, and **Breeds** shows how many of the 141 verified breeds you have.

## 0.30.0 - 2026-11-27 - Dog faces float up for a lifer
- A new lifer no longer gets balloons. Instead, the breed's face floats slowly up the screen in little circles on strings, like the faces on your life list.
- For a new cross, both breeds' faces float up together, taking turns.

## 0.29.1 - 2026-11-27 - Social shows the newest posts first
- The Social feed is now in the order sightings were posted, newest at the top, so a sighting from an older photo no longer gets buried further down.
- Each post shows the day it was posted. If the dog was seen on a different day, that date shows underneath as "Seen".

## 0.29.0 - 2026-11-27 - Crosses are lifers
- The first time you spot each cross breed, like a Labrador Retriever x Poodle, it's now a **lifer**, with balloons.
- A Poodle x Labrador Retriever is the same cross as a Labrador Retriever x Poodle, so it only counts once. Crosses are always written with their breeds in A to Z order.
- Badges and the breed total on your life list still count breeds only.

## 0.28.0 - 2026-11-27 - Spotted! in two steps
- **Spotted!** is now two short steps instead of one long form. First, add your photo and pick the breed (or the two breeds of a cross): Photo ID's suggestions and the breed list are right there. Tap **Continue** when you're happy with it.
- Then you see your photo and the breed (and whether it's new for your life list), and fill in the rest: tag the dog, its name, where and when you saw it, and your post. Tap **Spotted!** to post it.
- Changed your mind? **Change breed or photo** takes you back without losing what you've typed.

## 0.27.0 - 2026-11-27 - Log cross breeds
- On **Spotted!**, switch on **It's a cross breed** and pick its two breeds, for dogs like a Labrador Retriever x Poodle.
- Crosses show as **Breed A x Breed B** with a "Cross breed" label in Social and on your profile.
- Crosses don't count as lifers or towards badges, since the life list is for breeds. They get their own **Crosses** list on your life list.

## 0.26.0 - 2026-11-27 - Date and place from your photo
- Add a photo on **Spotted!** and the date it was taken fills in for you, with a suggested place name from where it was taken, like "Hyde Park, London". Change either if it's wrong.
- The place name comes from OpenStreetMap, sent only a rough spot (about 100 m). Your sighting saves just the place name, and the photo is still saved without its GPS location.
- Some phones and browsers (iPhone especially) remove these details when you pick a photo, and then nothing is filled in.

## 0.25.0 - 2026-11-27 - Compare Photo ID's guesses
- Each **Photo ID** suggestion now shows a photo of that breed next to its name, so you can compare it with your own photo and judge whether the guess is right.
- Tap **Pick** on the one that matches to fill in the breed.

## 0.24.1 - 2026-11-27 - Smoother dark mode switch
- The **Dark mode** switch now changes the colours straight away, without reloading the app. You stay right where you were in Settings.

## 0.24.0 - 2026-11-27 - Hand-drawn icons and a dark mode switch
- The tabs at the bottom have new hand-drawn icons in the same pencil style as the logo.
- Emoji are gone from the app: every badge has its own pencil sketch, and so do ticks, tips and places in Social.
- New **Dark mode** switch in **Settings > Appearance**. The app starts in light mode, whatever your phone is set to. Switching reloads the page and keeps you signed in.

## 0.23.0 - 2026-11-27 - 41 more breeds
- The life list now has **141 breeds**: the 100 most popular, plus 41 more, from the Afghan Hound and Gordon Setter to the Japanese Chin and Xoloitzcuintli.
- They're all breeds **Photo ID** can recognise, so it can now suggest 114 of our breeds.
- Each new breed has a photo, an intro and a fun fact. They're listed after the top 100, A to Z.
- Five new badges: every 10 breeds after 100, and Leader of the pack for spotting all 141.

## 0.22.0 - 2026-11-27 - A fresh new look
- Cerberus has a logo: a pencil sketch of a dachshund's head. It's on the sign-in screen, at the top of the app and on your browser tab.
- New colours: pastel pistachio green, with plum for the special bits like badges and the new-update dot. Light and dark mode both get the new look.
- New fonts: handwritten headings and a softer, rounder font for everything else.
- Everything is still where it was: same tabs, same buttons.

## 0.21.0 - 2026-11-27 - Photo ID
- Add a photo on **Spotted!** and **Photo ID** suggests the breed: up to 3 guesses, each marked "Very likely", "Possible" or "Long shot".
- Tap a guess to fill in the breed, then check it before you post. You can always pick a different breed yourself.
- If Photo ID isn't sure, or can't see a dog, it says so and you pick the breed as usual.
- This first version knows 73 of our 100 breeds. Breeds like the Dachshund, Bulldog and Cane Corso are coming in a smarter version.
- Your photo is checked on our own server and never sent to another company.

## 0.20.0 - 2026-11-26 - More badges, now in Social
- There's now a badge every 5 breeds, 21 in all: from Puppy steps (5 breeds) and Frisbee fetcher (20) to Dog star (90) and Best in show (95). See them all in **Profile > Badges**.
- When a member earns a badge, the **Social** feed shows it on the sighting that earned it, like "Earned the Pack of 10 badge".
- Only verified breeds count, as on your profile. If you've switched sharing off, your badges stay private too.

## 0.19.1 - 2026-11-26 - Fix for Your sightings
- Fixed an error at the bottom of **Profile** when some of your sightings had a place ("Where") filled in and others didn't.

## 0.19.0 - 2026-11-26 - A proper photo button
- Adding a photo on **Spotted!** is now one **Add photo** button at the top. On your phone it opens the usual choice: take a photo or pick one from your library.
- Your photo shows straight away as a preview, with **Change** and **Remove** buttons.
- Your dog's profile photo works the same way.

## 0.18.0 - 2026-11-26 - Add your own breeds
- Every breed on the life list is now a **verified breed** (tap one to see the label).
- Can't find the breed you spotted? Type it into **Breed** on **Spotted!** and pick "Add". It's logged with an **Unverified breed** badge.
- Breeds you add go on a list we review, so you're helping us choose which breeds to add next. Other members can pick them too.
- Unverified breeds sit under **Unverified breeds** at the bottom of your life list. They don't count as lifers or towards badges until we verify them, and then your earlier sightings count straight away.

## 0.17.1 - 2026-11-26 - Tagging a dog fills in its name straight away
- When you tag a dog on **Spotted!**, its name and breed now appear in the form straight away, so you can see them (and change them) before you post.

## 0.17.0 - 2026-11-26 - Say hello to Spotted!
- The **Post** tab is now **Spotted!**, the place to log every dog you see.
- The button to log a dog now says **Spotted!**, and the life list counts your **Spotted** dogs.

## 0.15.1 - 2026-11-26 - Tagged dogs fill in their name
- When you tag a dog in a post and leave **Dog's name** empty, the tagged dog's name is filled in for you, just like its breed. Tag several dogs and you get "Rex and Bella".
- You can tag as many dogs as you like in one post.

## 0.15.0 - 2026-11-26 - Dog ID is now Post
- The **Dog ID** tab is now called **Post**, with a new icon. It works just the same: pick the breed, tag dogs, add the details and an optional photo, then log it.
- This is the first step towards making Post the place to share your dogs and spot new ones.

## 0.14.0 - 2026-11-26 - Dog profiles and tags
- Give your own dogs a profile in **Profile > Your dogs**: a unique @username, their name, breed, a short bio and a photo.
- Tag dogs in your sightings by their @username, on the Dog ID tab. Tag a dog and leave Breed empty, and we'll use that dog's breed.
- The Social feed now shows the dogs tagged in each sighting, and photos on shared sightings. Switch sharing off in Settings > Privacy and your photos stay private.
- **Find a dog** in Social shows any dog's profile and the latest posts it's tagged in.
- If you'd listed your dogs on your profile before, they now have dog profiles of their own.

## 0.13.1 - 2026-11-26 - "Forgot your password?" removed for now
- We've taken out **Forgot your password?** from the sign-in screen for now, because the reset emails couldn't be sent yet. If you forget your password and your email is a Google (Gmail) account, use **Continue with Google**: it opens your same account.

## 0.13.0 - 2026-11-26 - Photos on your sightings
- Add a photo when you log a dog: take one with your phone's camera or pick one from your photos. It's optional, so you can still log a sighting without one.
- Your photos show on your sightings in Profile. Only you can see them.
- Photos are saved smaller, and without the location your phone may have stored in them.
- This is the first step towards Photo ID, where the app will suggest the breed from your photo.

## 0.12.0 - 2026-11-26 - Badges
- Earn badges as your life list grows: one for your first lifer, then for 10, 25, 50 and all 100 breeds.
- See them in Profile > Badges, with the date you earned each one, or how many breeds you still need.
- The life list shows how many breeds until your next badge, and you get a message the moment you earn one.

## 0.11.0 - 2026-11-26 - Forgot your password?
- Tap **Forgot your password?** on the sign-in screen and we'll email you a link to choose a new one.
- The link works once. Opening it signs you in and asks for your new password before anything else.

## 0.10.2 - 2026-11-26 - "Keep me signed in" really keeps you signed in
- Ticking **Keep me signed in** now keeps you signed in for 30 days. Before, you were often signed out after about an hour away, even with the box ticked.
- Coming back to a tab you left open on your phone or computer no longer signs you out.

## 0.10.1 - 2026-11-24 - Breed pictures show the dog's face
- The small breed photos on your life list, profile pictures and Social now zoom in on each dog's face, instead of showing whatever was in the middle of the photo.

## 0.10.0 - 2026-11-24 - Breed photos everywhere
- Your life list now shows a small photo of every breed. Breeds you've spotted are in colour with a tick; ones still to find are greyed out.
- Pick any breed's photo as your profile picture in Profile > Edit profile. It shows on your profile and next to your posts in Social. If you chose an emoji before, you keep it until you pick a photo.

## 0.9.1 - 2026-11-18 - Clearer sharing for new members
- When you join, a popup now tells you that other members can see your sightings in Social, including where you saw each dog, and lets you turn sharing off straight away.

## 0.9.0 - 2026-11-18 - Breed profiles
- Tap any breed on your life list to open its profile: a photo, a short intro, where it comes from, its temperament and a fun fact.
- Works for breeds you haven't spotted yet too, so you know what to look out for.

## 0.8.1 - 2026-11-18 - Smoother updates
- Fixed the app sometimes showing an error right after an update. New versions now load cleanly, and you stay signed in.

## 0.8.0 - 2026-11-18 - Profiles and a Social feed
- Make your profile your own: pick a username, a dog emoji as your picture, your favourite breed, and add your own dogs.
- The Social tab now shows the latest sightings from everyone in the community.
- Your sightings are shared by default. You can switch sharing off any time in Settings > Privacy.

## 0.7.1 - 2026-11-18 - Tabs easier to tap on phones
- On phones, the tab bar now sits above the Streamlit badge in the bottom corner, so Social and Settings are no longer covered.

## 0.7.0 - 2026-11-18 - A dot for new updates
- An orange dot on Settings tells you when there's an update you haven't seen yet.
- Open Settings to see it: the newest update is marked "New" and the dot goes away, on all your devices.

## 0.6.1 - 2026-11-18 - Keep me signed in, fixed
- "Keep me signed in" now works on the live app: close the tab, come back within 30 days, and you're still signed in.

## 0.6.0 - 2026-11-18 - What's new and what's next
- See recent updates and the app's version number in Settings.
- See which features are coming next, and give a +1 to the ones you want most.
- Suggest your own ideas for new features.

## 0.5.1 - 2026-11-18 - Smoother Google sign-in
- Continue with Google now opens in the same tab instead of a new one.

## 0.5.0 - 2026-11-18 - Keep me signed in
- Stay signed in for 30 days on your device, so you don't have to sign in every visit.

## 0.4.0 - 2026-11-18 - A bottom tab bar
- New tabs at the bottom of the screen, like a phone app: Dog ID, Life list, Profile, Social and Settings.

## 0.3.1 - 2026-11-17 - Google sign-in fix
- Fixed Google sign-in sometimes failing when you came back to the app.

## 0.3.0 - 2026-11-17 - Continue with Google
- Sign in with your Google account.
- A layout made for phones first.

## 0.2.0 - 2026-11-16 - Accounts
- Create an account, so your sightings are saved and private to you.

## 0.1.0 - 2026-11-16 - First release
- Log the dogs you spot and build a life list of the top 100 breeds.
- Your first sighting of a breed is a lifer.
