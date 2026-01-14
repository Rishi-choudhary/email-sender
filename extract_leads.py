import json

# Read the full leads file
with open('sample_leads_shopify.json', 'r') as f:
    all_leads = json.load(f)

# Extract first 5 leads that have valid emails
leads_to_send = []
count = 0

for lead in all_leads:
    emails = lead.get('emails', [])
    # Skip if no emails or emails contain invalid patterns (like .svg files)
    valid_emails = [e for e in emails if '@' in e and not e.endswith('.svg') and not e.endswith('.com')]
    
    if valid_emails:
        # Use first valid email
        email = valid_emails[0]
        
        # Map the data to template format
        formatted_lead = {
            "email": email,
            "first_name": lead.get('decision_maker_name', 'there').split()[0] if lead.get('decision_maker_name') else 'there',
            "company_name": lead['company_name'],
            "source": lead.get('source', 'Shopify Partners Directory'),
            "primary_service": lead['services'][0] if lead.get('services') else 'custom theme development',
            "secondary_service": lead['services'][1] if len(lead.get('services', [])) > 1 else 'migration',
            "deliverable_1": "Custom outreach strategy analysis",
            "deliverable_2": "3 qualified leads delivered",
            "deliverable_3": "Conversion tracking setup",
            "price_usd": "497",
            "your_name": "Your Name"
        }
        
        leads_to_send.append(formatted_lead)
        count += 1
        print(f"{count}. {lead['company_name']} - {email}")
        
        if count >= 5:
            break

# Save the formatted leads
with open('first_5_leads.json', 'w') as f:
    json.dump(leads_to_send, f, indent=2)

print(f"\n✅ Created first_5_leads.json with {len(leads_to_send)} leads")
