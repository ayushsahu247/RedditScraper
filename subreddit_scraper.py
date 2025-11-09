import praw
import pandas as pd
import datetime
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def reddit_scraper(subreddit_name, post_limit=100, sort_by='hot', time_filter='all'):
    """
    Scrape posts from a specified subreddit and save data to a CSV file.
    
    Parameters:
    - subreddit_name (str): Name of the subreddit to scrape (without r/)
    - post_limit (int): Maximum number of posts to scrape
    - sort_by (str): How to sort posts ('hot', 'new', 'top', 'rising', 'controversial')
    - time_filter (str): Time filter for 'top' and 'controversial' ('hour', 'day', 'week', 'month', 'year', 'all')
    """
    try:
        # Initialize Reddit API
        reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent=os.getenv('REDDIT_USER_AGENT', f'script:subreddit_scraper:v1.0 (by /u/{os.getenv("REDDIT_USERNAME", "username")})')
        )
        
        # Access the subreddit
        subreddit = reddit.subreddit(subreddit_name)
        
        # Get posts based on sort method
        if sort_by == 'hot':
            posts = subreddit.hot(limit=post_limit)
        elif sort_by == 'new':
            posts = subreddit.new(limit=post_limit)
        elif sort_by == 'top':
            posts = subreddit.top(time_filter=time_filter, limit=post_limit)
        elif sort_by == 'rising':
            posts = subreddit.rising(limit=post_limit)
        elif sort_by == 'controversial':
            posts = subreddit.controversial(time_filter=time_filter, limit=post_limit)
        else:
            raise ValueError("Invalid sort_by value. Choose from 'hot', 'new', 'top', 'rising', 'controversial'")
        
        # Create a list to store the post data
        posts_data = []
        
        # Iterate through posts and extract data
        for post in posts:
            # Convert UTC timestamp to datetime
            post_date = datetime.datetime.fromtimestamp(post.created_utc)
            
            # Extract relevant data
            post_data = {
                'post_id': post.id,
                'title': post.title,
                'author': str(post.author),
                'score': post.score,
                'upvote_ratio': post.upvote_ratio,
                'num_comments': post.num_comments,
                'created_utc': post_date.strftime('%Y-%m-%d %H:%M:%S'),
                'permalink': f"https://www.reddit.com{post.permalink}",
                'url': post.url,
                'is_self': post.is_self,
                'selftext': post.selftext if post.is_self else '',
                'flair': post.link_flair_text if hasattr(post, 'link_flair_text') else ''
            }
            
            posts_data.append(post_data)
            
            # Add a small delay to be respectful to Reddit's servers
            time.sleep(0.1)
        
        # Create a DataFrame from the posts data
        df = pd.DataFrame(posts_data)
        
        # Create filename with subreddit name and timestamp
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{subreddit_name}_{sort_by}_{timestamp}.csv"
        
        # Save to CSV
        df.to_csv(filename, index=False, encoding='utf-8')
        
        print(f"Successfully scraped {len(posts_data)} posts from r/{subreddit_name}")
        print(f"Data saved to {filename}")
        
        return df
    
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

if __name__ == "__main__":
    # Example usage
    subreddit_name = input("Enter subreddit name (without r/): ")
    post_limit = int(input("Enter maximum number of posts to scrape: "))
    
    sort_options = ['hot', 'new', 'top', 'rising', 'controversial']
    print("Sort options:", ", ".join(sort_options))
    sort_by = input("How to sort posts: ")
    
    time_filter = 'all'
    if sort_by in ['top', 'controversial']:
        time_options = ['hour', 'day', 'week', 'month', 'year', 'all']
        print("Time filter options:", ", ".join(time_options))
        time_filter = input("Enter time filter: ")
    
    reddit_scraper(subreddit_name, post_limit, sort_by, time_filter)