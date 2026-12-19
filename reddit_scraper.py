"""Reddit Scraper: get Reddit posts, comments, subreddits and search results as a CSV file for Excel or as JSON. No Reddit API key or app needed.

python reddit_scraper.py search "espresso machine" --subreddit coffee --sort top --time year --most 100 --out posts.csv
python reddit_scraper.py comments https://www.reddit.com/r/nasa/comments/1yfdu3e/ --most 500 --out discussion.csv
python reddit_scraper.py find espresso

Needs Python 3.9 or newer and no other packages.
"""
import argparse
import csv
import json
import os
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_KEY = os.getenv("SOCIALROWS_API_KEY") or "YOUR_API_KEY"  # free at https://socialrows.com/dashboard/api-keys

COMMANDS = {  # name: (endpoint, option, what you get)
    "search": ("reddit/search", "query", "Posts that match words"),
    "subreddit": ("reddit/subreddit-posts", "subreddit", "Posts of a subreddit"),
    "comments": ("reddit/comments", "url", "The whole discussion below a post, replies included"),
    "topic": ("reddit/topic", "query", "Posts about a topic together with their best comments"),
    "user": ("reddit/posts", "username", "Posts of a user"),
    "find": ("reddit/search-subreddits", "query", "Subreddits about a topic"),
}


def get(endpoint, **options):
    """One page of results."""
    query = urlencode({k: v for k, v in options.items() if v})
    request = Request(f"https://api.socialrows.com/v1/{endpoint}?{query}", headers={"X-API-Key": API_KEY, "User-Agent": "reddit-scraper"})
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response)
    except HTTPError as e:
        raise RuntimeError(json.load(e)["error"]["message"]) from None


def scrape(command, target, most=50, **options):
    """Loads page after page until there are enough rows."""
    endpoint, option, _ = COMMANDS[command]
    rows, cursor = {}, None
    while len(rows) < most:
        page, before = get(endpoint, cursor=cursor, **{**options, option: target}), len(rows)
        for row in flat(page["data"]):
            rows.setdefault(next((v for k, v in row.items() if k.endswith("_id") and v), len(rows)), row)
        cursor = page["next_cursor"]
        if not cursor or len(rows) == before:
            break
    return list(rows.values())[:most]


def flat(rows, depth=0):
    """Replies below replies become rows of their own."""
    for row in rows:
        replies = row.pop("replies", None) or []
        yield {**row, "depth": depth}
        yield from flat(replies, depth + 1)


def save(rows, file):
    """A .json file has everything, a .csv file opens in Excel."""
    if file.endswith(".json"):
        with open(file, "w", encoding="utf8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)
        return
    columns = [c for c in dict.fromkeys(k for row in rows for k in row) if any(row.get(c) for row in rows)]
    with open(file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, columns)
        writer.writeheader()
        writer.writerows({c: row.get(c) for c in columns} for row in rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter, epilog="commands:\n" + "\n".join(f"  {n:<12}{c[2]}, give it a {c[1]}" for n, c in COMMANDS.items()))
    parser.add_argument("command", choices=COMMANDS, metavar="command")
    parser.add_argument("targets", nargs="+", help="one or more, with spaces between them")
    parser.add_argument("--most", type=int, default=50, help="rows per target, 50 if you leave it out")
    parser.add_argument("--out", help="a .csv or .json file")
    parser.add_argument("--sort", help="the order, for example top or new")
    parser.add_argument("--subreddit", help="only this community")
    parser.add_argument("--time", help="day, week, month, year or all")
    args = vars(parser.parse_args())
    command, targets, out, results = args.pop("command"), args.pop("targets"), args.pop("out"), []
    for target in targets:
        try:
            results += scrape(command, target, **args)
        except RuntimeError as e:
            print(f"{target}: {e}", file=sys.stderr)
    if out and results:
        save(results, out)
        print(f"{len(results)} rows saved to {out}")
    else:
        print(json.dumps(results, indent=2))
