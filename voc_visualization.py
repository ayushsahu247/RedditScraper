import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
# Set the style
sns.set_style('whitegrid')

# Adding a custom font - using system fonts that are likely to be available
try:
    font_path = 'C:/Windows/Fonts/Segoe UI.ttf'  # Windows path
    font_manager.fontManager.addfont(font_path)
    plt.rcParams['font.family'] = 'Segoe UI'
except:
    try:
        font_path = '/Library/Fonts/Arial.ttf'  # Mac path
        font_manager.fontManager.addfont(font_path)
        plt.rcParams['font.family'] = 'Arial'
    except:
        plt.rcParams['font.family'] = 'sans-serif'

# Create a color palette
colors = ["#4B8BBE", "#306998", "#FFD43B", "#646464"]
custom_cmap = LinearSegmentedColormap.from_list("custom_palette", colors)

# Create a figure with subplots
fig = plt.figure(figsize=(16, 12))
fig.suptitle('Voice of Customer Analysis: ProductivityApps Subreddit', fontsize=20, fontweight='bold')

# 1. Sentiment Distribution in Titles
ax1 = plt.subplot(221)
title_sentiment = pd.DataFrame({
    'Sentiment': ['Neutral', 'Positive', 'Negative'],
    'Percentage': [61.87, 31.99, 6.13]
})
title_sentiment = title_sentiment.sort_values('Percentage', ascending=False)

# Use matplotlib's bar function instead of seaborn
bars = ax1.bar(title_sentiment['Sentiment'], title_sentiment['Percentage'], color=colors[:3])
ax1.set_title('Sentiment Distribution in Titles', fontsize=16, fontweight='bold')
ax1.set_xlabel('')
ax1.set_ylabel('Percentage (%)', fontsize=12)

# Add text labels above bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=10)

# 2. Sentiment Distribution in Selftext
ax2 = plt.subplot(222)
selftext_sentiment = pd.DataFrame({
    'Sentiment': ['Neutral', 'Positive', 'Negative'],
    'Percentage': [51.28, 47.04, 1.67]
})
selftext_sentiment = selftext_sentiment.sort_values('Percentage', ascending=False)

bars = ax2.bar(selftext_sentiment['Sentiment'], selftext_sentiment['Percentage'], color=colors[:3])
ax2.set_title('Sentiment Distribution in Selftext', fontsize=16, fontweight='bold')
ax2.set_xlabel('')
ax2.set_ylabel('Percentage (%)', fontsize=12)

# Add text labels above bars
for bar in bars:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=10)

# 3. Top Themes in Titles
ax3 = plt.subplot(223)
title_themes = pd.DataFrame({
    'Theme': ['AI', 'Productivity', 'Free', 'Built', 'Looking', 'Time', 'Help', 'Notes'],
    'Mentions': [130, 126, 88, 81, 68, 58, 38, 36]
})
title_themes['Percentage'] = (title_themes['Mentions'] / title_themes['Mentions'].sum() * 100)
title_themes = title_themes.sort_values('Mentions', ascending=False).head(8)

# Use viridis colormap if available, otherwise use a fallback
try:
    viridis_colors = plt.cm.viridis(np.linspace(0, 1, len(title_themes)))
except:
    viridis_colors = plt.cm.cool(np.linspace(0, 1, len(title_themes)))

bars = ax3.bar(title_themes['Theme'], title_themes['Percentage'], color=viridis_colors)
ax3.set_title('Top Themes in Titles (% of Total Mentions)', fontsize=16, fontweight='bold')
ax3.set_xlabel('')
ax3.set_ylabel('Percentage (%)', fontsize=12)

# Add text labels above bars
for bar in bars:
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.5,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=10)

plt.setp(ax3.get_xticklabels(), rotation=45, ha='right')

# 4. Top Unfulfilled Needs
ax4 = plt.subplot(224)
unfulfilled_needs = pd.DataFrame({
    'Need': ['Apps', 'Time', 'What', 'Like', 'Do', 'Tasks', 'Productivity'],
    'Mentions': [141, 122, 121, 114, 110, 97, 94]
})
unfulfilled_needs['Percentage'] = (unfulfilled_needs['Mentions'] / unfulfilled_needs['Mentions'].sum() * 100)
unfulfilled_needs = unfulfilled_needs.sort_values('Mentions', ascending=False)

# Use a standard colormap instead of rocket
hot_colors = plt.cm.hot(np.linspace(0, 0.7, len(unfulfilled_needs)))
bars = ax4.bar(unfulfilled_needs['Need'], unfulfilled_needs['Percentage'], color=hot_colors)
ax4.set_title('Top Unfulfilled Needs (% of Total Mentions)', fontsize=16, fontweight='bold')
ax4.set_xlabel('')
ax4.set_ylabel('Percentage (%)', fontsize=12)

# Add text labels above bars
for bar in bars:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 0.5,
             f'{height:.1f}%', ha='center', va='bottom', fontsize=10)

plt.setp(ax4.get_xticklabels(), rotation=45, ha='right')

# Add a text box with key insights
insights_text = """Key Insights:
• Titles are mostly neutral (61.9%), while selftext is more balanced between neutral (51.3%) and positive (47.0%)
• AI and productivity are the most mentioned topics in titles
• Users are actively seeking help with time management and tasks
• Many users express frustration with existing apps and struggle to find the right solution
• There's significant interest in AI-powered, free productivity tools"""

fig.text(0.5, 0.02, insights_text, ha='center', va='center', fontsize=12, 
         bbox=dict(facecolor='#f0f0f0', alpha=0.5, boxstyle='round,pad=1'))

plt.tight_layout(rect=[0, 0.05, 1, 0.95])

# Save the figure
plt.savefig('voc_analysis_visualization.png', dpi=300, bbox_inches='tight')

# Display the figure
plt.show()

# Create a bonus visualization: Sentiment Comparison
fig, ax = plt.subplots(figsize=(10, 6))

# Prepare data for grouped bar chart
categories = ['Neutral', 'Positive', 'Negative']
title_values = [61.87, 31.99, 6.13]
selftext_values = [51.28, 47.04, 1.67]

x = np.arange(len(categories))
width = 0.35

rects1 = ax.bar(x - width/2, title_values, width, label='Title', color=colors[0])
rects2 = ax.bar(x + width/2, selftext_values, width, label='Selftext', color=colors[2])

# Add labels and title
ax.set_title('Sentiment Comparison: Title vs. Selftext', fontsize=16, fontweight='bold')
ax.set_xlabel('Sentiment Category', fontsize=12)
ax.set_ylabel('Percentage (%)', fontsize=12)
ax.set_xticks(x)
ax.set_xticklabels(categories)
ax.legend()

# Add value labels on bars
def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.1f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom')

autolabel(rects1)
autolabel(rects2)

plt.tight_layout()
plt.savefig('sentiment_comparison.png', dpi=300, bbox_inches='tight')
plt.show()

# Create a donut chart for sentiment distribution
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))

# Title sentiment donut chart
title_data = [61.87, 31.99, 6.13]
title_labels = ['Neutral', 'Positive', 'Negative']
title_colors = ['#646464', '#4B8BBE', '#FFD43B']
title_explode = (0.05, 0.05, 0.05)

ax1.pie(title_data, explode=title_explode, labels=title_labels, colors=title_colors,
        autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
ax1.set_title('Title Sentiment Distribution', fontsize=16, fontweight='bold')
# Draw a white circle at the center to make it a donut chart
centre_circle = plt.Circle((0, 0), 0.5, fc='white')
ax1.add_patch(centre_circle)
ax1.axis('equal')

# Selftext sentiment donut chart
selftext_data = [51.28, 47.04, 1.67]
selftext_labels = ['Neutral', 'Positive', 'Negative']
selftext_colors = ['#646464', '#4B8BBE', '#FFD43B']
selftext_explode = (0.05, 0.05, 0.05)

ax2.pie(selftext_data, explode=selftext_explode, labels=selftext_labels, colors=selftext_colors,
        autopct='%1.1f%%', shadow=True, startangle=90, textprops={'fontsize': 12})
ax2.set_title('Selftext Sentiment Distribution', fontsize=16, fontweight='bold')
# Draw a white circle at the center to make it a donut chart
centre_circle = plt.Circle((0, 0), 0.5, fc='white')
ax2.add_patch(centre_circle)
ax2.axis('equal')

plt.tight_layout()
plt.savefig('sentiment_donuts.png', dpi=300, bbox_inches='tight')
plt.show()