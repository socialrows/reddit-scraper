# Reddit Scraper

Get Reddit posts, comments, subreddits and search results as a CSV file for Excel or as JSON. No Reddit API key or app needed.

A small Python program for public Reddit data. Search all of Reddit or one subreddit, save whole discussions with every reply, and open them in Excel. You don't have to register an app with Reddit.

## Start

1. Download [reddit_scraper.py](https://raw.githubusercontent.com/socialrows/reddit-scraper/main/reddit_scraper.py). It needs Python 3.9 or newer and no other packages.
2. Create a free key at [socialrows.com](https://socialrows.com/dashboard/api-keys). 100 requests are free, no card needed.
3. Open the file and put your key where it says `YOUR_API_KEY`. Or set it as `SOCIALROWS_API_KEY`, that is safer if you share your code.

Then try it:

**What do people say about a product?**

```
python reddit_scraper.py search "espresso machine" --subreddit coffee --sort top --time year --most 100 --out posts.csv
```

**Save a whole discussion**

```
python reddit_scraper.py comments https://www.reddit.com/r/nasa/comments/1yfdu3e/ --most 500 --out discussion.csv
```

**Find communities for a topic**

```
python reddit_scraper.py find espresso
```

## What you get

Real rows from `subreddit nasa`, shortened. The file has more columns, such as the link of every row.

| published_at | like_count | comment_count | title |
|---|---|---|---|
| 2026-12-07 | 3,654 | 47 | NASA's first images from the Roman Space Telescope |
| 2026-11-17 | 2,909 | 78 | NASA wants people around the world to flash Morse code at Voyager 1 to |
| 2026-12-06 | 2,111 | 31 | Making all of Cassini's images accessible |

## Commands

| Command | You give it | You get | Credits per page |
|---|---|---|---|
| `search` | words | Posts that match words | 1 |
| `subreddit` | subreddit | Posts of a subreddit | 1 |
| `comments` | link | The whole discussion below a post, replies included | 1 |
| `topic` | words | Posts about a topic together with their best comments | 3 |
| `user` | username | Posts of a user | 1 |
| `find` | words | Subreddits about a topic | 1 |

You can give several at once, with spaces between them.

- `--most 200`: how many rows you want per target, 50 if you leave it out
- `--out file.csv`: `.csv` opens in Excel, `.json` has everything. Without it the result is printed
- `--sort`: the order, for example `top` or `new`
- `--subreddit coffee`: only this community
- `--time`: `day`, `week`, `month`, `year` or `all`, together with `--sort top`

## In your own code

```python
from reddit_scraper import save, scrape

rows = scrape("search", "marathon tips", most=100)
save(rows, "results.csv")
```

Every row is a dictionary with the same names on every platform, such as `like_count`, `published_at` and `content_url`.

## In Claude, Codex or Cursor

You can also just ask your assistant. One command connects it:

```
npx -y socialrows-reddit-scraper-mcp install claude
```

Use `codex` or `cursor` instead of `claude` if you like. Then ask: "What do people on Reddit dislike about our biggest competitor?" [More about it](https://socialrows.com/reddit-mcp)

## Good to know

- **What does it cost?** 100 requests are free. After that you buy credits once, from $49 for 25,000, and they never expire. Failed and empty requests are free. [Prices](https://socialrows.com/pricing)
- **What does it read?** Only what everybody can see. Private accounts and deleted content don't work.
- **May I use the data?** Public posts can still contain personal data and other people's work. Please respect the law and the rules that apply to you.
- **Something doesn't work?** [Open an issue](https://github.com/socialrows/reddit-scraper/issues) or write to hello@socialrows.com.

More: [all endpoints](https://socialrows.com/reddit-api), [documentation](https://socialrows.com/docs)

The program is free to use under the MIT license. The data comes from the [SocialRows](https://socialrows.com) API. Not affiliated with the platforms named here.
