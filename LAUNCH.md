# Launch Cutglance on Friday, December 18, 2026

Schedule by **Thursday, December 17 at 11:59 PM Pacific**. Allow time for external processing. Product Hunt says a fresh YouTube upload may take [up to about 12 hours](https://help.producthunt.com/en/articles/11869741-youtube-link-troubleshooting) to work in the gallery.

## Publish the repository and sample first

The GitHub integration denied repository creation. These are the intended URLs. Publish before pasting them into Product Hunt. Use the supplied Git bundle with Git and a GitHub CLI already authorized for ibrhmyi.

~~~sh
git clone --branch main cutglance.bundle cutglance
cd cutglance
git remote remove origin
gh repo create ibrhmyi/cutglance --public --source=. --remote=origin --push
~~~

If working in the original local checkout, run just the last command from its root. The ZIP also contains a plain source snapshot. If using that copy, initialize it with `git init -b main`, `git add .` and `git commit -m "Release Cutglance"` first. Prefer the bundle to preserve the pre-test criteria commit.

1. Open [Actions](https://github.com/ibrhmyi/cutglance/actions) and check that **Local review** passes on main. The local test command is `python3 -m unittest discover -s tests -v`.
2. Open [Settings → Pages](https://github.com/ibrhmyi/cutglance/settings/pages). Under **Build and deployment**, select **Deploy from a branch**, then **main**, **/docs**, **Save**. Wait for the Pages build to finish.
3. Open the sample URL below in a private window. Check **Open the sample report** and play the cut.

## Owner checklist

1. **Try it in Codex (about five minutes).** The blind runs used Devin with GPT-6.3 Astra. Codex itself is untested. In a fresh project folder with a short demo named launch.mp4, Python 3.9+, FFmpeg, ffprobe and Node 22.22+, run the install line below and choose Codex. Start Codex with GPT-6.3 Astra and paste the prompt. Open report.html, jump to a note and check notes.md and cut.mp4 beside your source.
2. **Upload launch/cut.mp4 to YouTube.** Allow embedding and use a public or unlisted link. Check it plays while signed out. Copy the watch URL.
3. **Create the post.** Go to [Product Hunt](https://www.producthunt.com/), click **Submit**, paste the product URL and select **Get started**. Paste the fields below. Choose Free. Add yourself as maker. Use launch/logo.png and the three numbered PNGs in order. Add the YouTube URL to launch media and the sample link as a demo. Paste the maker comment.
4. **Opt into the [GPT-6.3 Astra Challenge](https://www.producthunt.com/contests/gpt-6-3-astra-challenge).** Verify the opt-in is attached to this launch.
5. **Schedule Launch** for **Friday, December 18, 2026**. Verify the scheduled date and challenge entry before Thursday at 11:59 PM PT.

~~~sh
DISABLE_TELEMETRY=1 npx skills add ibrhmyi/cutglance
~~~

> Review my demo video ./launch.mp4

## Copy for Product Hunt

**Name**

Cutglance

**Tagline**

Find where your demo loses people and what to keep

**Description**

Give your agent a product demo. Cutglance flags confusing moments with timestamps and evidence, then makes a captioned cut aiming for 45 seconds. Click any note in the offline report to see what happened. Free, open source and built for the agent you already use.

**Product URL and sample page**

https://ibrhmyi.github.io/cutglance/

**Repository**

https://github.com/ibrhmyi/cutglance

**Interactive demo**

https://ibrhmyi.github.io/cutglance/report.html

**First maker comment**

I know where every button is in my own product. That makes me a poor judge of whether a stranger can follow my demo.

I built Cutglance to get a second pair of eyes before posting. In one test, the narration said “Click Export” while the pointer sat on “Connect bank.” The review took me straight to that frame.

Local scripts measure screen changes, stillness, silence and loudness. GPT-6.3 Astra looks at timestamped contact sheets alongside those measurements and any timed transcript, flags confusing moments and picks the highlights. FFmpeg renders captions and close-ups. The sample is an unedited blind run on a recording of Cutglance itself.

It’s free because it runs in the agent you already have. Your plan’s limits apply. Your model sees your prompt, paths, tool output, up to 60 sampled frames, timing and change data, available transcript text and the notes. The scripts send nothing over the network. The offline report embeds the footage, so check it before sharing.

What’s one moment in your demo that always needs an explanation?
