"""
Alert service for sending notifications about arbitrage opportunities.
"""

import os
import sys
import json
import requests
from datetime import datetime
from typing import List, Dict, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config


class DiscordAlert:
    """Send alerts via Discord webhook."""

    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url or config.DISCORD_WEBHOOK_URL

    def send(self, message: str, embed: Dict = None) -> bool:
        """Send a message to Discord."""
        if not self.webhook_url:
            print("Discord webhook URL not configured")
            return False

        payload = {"content": message}

        if embed:
            payload["embeds"] = [embed]

        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Failed to send Discord alert: {e}")
            return False

    def send_arb_alert(self, arb: Dict) -> bool:
        """Send a formatted arbitrage opportunity alert."""
        # Color based on margin (green = better)
        if arb['margin'] >= 5:
            color = 0x00FF00  # Green
        elif arb['margin'] >= 2:
            color = 0xFFFF00  # Yellow
        else:
            color = 0xFFA500  # Orange

        embed = {
            "title": f"Arbitrage Alert: {arb['margin']:.2f}% Edge",
            "description": f"**{arb['event']}**",
            "color": color,
            "fields": [
                {
                    "name": f"{arb['side1']['team']}",
                    "value": f"`{arb['side1']['price']:+.0f}` on **{arb['side1']['platform']}**",
                    "inline": True
                },
                {
                    "name": f"{arb['side2']['team']}",
                    "value": f"`{arb['side2']['price']:+.0f}` on **{arb['side2']['platform']}**",
                    "inline": True
                },
                {
                    "name": "Market",
                    "value": arb.get('type', 'moneyline').upper(),
                    "inline": True
                },
                {
                    "name": "Sport",
                    "value": arb.get('sport', 'N/A').upper(),
                    "inline": True
                }
            ],
            "footer": {
                "text": "Sports Arbitrage Bot"
            },
            "timestamp": datetime.utcnow().isoformat()
        }

        return self.send(None, embed)

    def send_scan_summary(self, scan_results: Dict) -> bool:
        """Send a summary of a completed scan."""
        opps = scan_results.get('opportunities', [])
        num_opps = len(opps)

        if num_opps == 0:
            color = 0x808080  # Gray
            description = "No arbitrage opportunities found this scan."
        else:
            color = 0x00FF00  # Green
            description = f"Found **{num_opps}** arbitrage opportunities!"

        # Build opportunities list
        opp_text = ""
        for opp in opps[:5]:  # Show top 5
            opp_text += f"• {opp['event']}: **{opp['margin']:.2f}%**\n"

        if num_opps > 5:
            opp_text += f"_...and {num_opps - 5} more_"

        embed = {
            "title": "Scan Complete",
            "description": description,
            "color": color,
            "fields": [
                {
                    "name": "Sports Scanned",
                    "value": ", ".join(s.upper() for s in scan_results.get('sports', [])),
                    "inline": True
                },
                {
                    "name": "API Credits Used",
                    "value": str(scan_results.get('credits_used', 'N/A')),
                    "inline": True
                }
            ],
            "footer": {
                "text": "Sports Arbitrage Bot"
            },
            "timestamp": datetime.utcnow().isoformat()
        }

        if opp_text:
            embed["fields"].append({
                "name": "Top Opportunities",
                "value": opp_text,
                "inline": False
            })

        return self.send(None, embed)


def send_test_alert():
    """Send a test alert to verify webhook is working."""
    alert = DiscordAlert()

    test_arb = {
        'sport': 'nba',
        'event': 'Test Team A vs Test Team B',
        'type': 'moneyline',
        'margin': 2.5,
        'side1': {'team': 'Team A', 'price': 150, 'platform': 'Kalshi'},
        'side2': {'team': 'Team B', 'price': -140, 'platform': 'Polymarket'}
    }

    print("Sending test alert...")
    success = alert.send_arb_alert(test_arb)

    if success:
        print("Test alert sent successfully!")
    else:
        print("Failed to send test alert. Check your webhook URL.")

    return success


if __name__ == "__main__":
    send_test_alert()
