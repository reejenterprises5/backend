---
name: channel-analytics
description: Read the channel's YouTube performance (views, CTR, average view duration and retention, traffic sources, subscribers, comments) via vidIQ tools and turn it into concrete recommendations for future episodes. Use 48h+ after publishing, weekly, or when asked how the channel is doing.
---

# Channel analytics (continuous improvement)

## Data sources
vidIQ MCP tools (load with ToolSearch "vidiq"): `vidiq_user_channels`,
`vidiq_channel_analytics`, `vidiq_channel_analytics_extended`,
`vidiq_channel_performance_trends`, `vidiq_video_stats`, `vidiq_video_comments`,
`vidiq_comment_insights`, `vidiq_subscriber_insights`, `vidiq_outliers`,
`vidiq_title_thumbnail_wins`. If the YouTube channel isn't connected, ask the
manager (the owner authorizes it). Without tools: ask the owner to paste
YouTube Studio numbers.

**Read-only.** Never update videos, thumbnails, titles, or reply to comments.

## Report `channel/analytics/YYYY-MM-DD.md`
1. Snapshot table per episode: views, CTR, avg view duration, % viewed, subs gained.
2. **Retention**: where viewers drop - map the drop times to paragraphs using
   the episode's `final/script.md` + chapters. Name the paragraph that lost them.
3. **Packaging**: CTR vs channel average - which title/thumbnail patterns win.
4. **Comments**: questions (-> `channel/ideas.md`), confusion (-> script lessons), praise.
5. **3-5 recommendations**, each: change, evidence, which agent/skill it affects.

Add lasting lessons to `channel/lessons.md` under "Audience".
