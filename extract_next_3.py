import json

# Read the full leads file
with open('sample_leads_shopify.json', 'r') as f:
    all_leads = json.load(f)

# Extract next 3 leads with valid emails (skip the first few we already sent to)
leads_to_send = []
count = 0
processed = 0

# Skip first 10 to get new leads
for lead in all_leads[10:]:
    emails = lead.get('emails', [])
    # Skip if no emails or emails contain invalid patterns
    valid_emails = [e for e in emails if e and '@' in str(e) and not str(e).endswith('.svg')]
    
    if valid_emails:
        email = valid_emails[0]
        
        # Map the data to template format
        formatted_lead = {
            "emails": [email],
            "email": email,
            "company_name": lead['company_name'],
            "source": lead.get('source', 'Shopify Partners Directory'),
        }
        
        leads_to_send.append(formatted_lead)
        count += 1
        print(f"{count}. {lead['company_name']} - {email}")
        
        if count >= 3:
            break

# Save the formatted leads
with open('next_3_leads.json', 'w') as f:
    json.dump(leads_to_send, f, indent=2)

print(f"\n✅ Created next_3_leads.json with {len(leads_to_send)} leads")
