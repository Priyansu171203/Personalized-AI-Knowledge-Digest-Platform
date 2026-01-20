from datetime import date


class Templates:
    @staticmethod
    def get_email_template(overview: str, articles: list[dict]) -> str:
        today = date.today().strftime("%B %d, %Y")

        articles_html = ""
        for article in articles:
            articles_html += f"""
            <tr>
              <td style="padding:20px 0 10px 0;">
                <h3 style="margin:0;font-size:18px;color:#000;">
                  {article["title"]}
                </h3>
              </td>
            </tr>

            <tr>
              <td style="padding:0 0 10px 0;font-size:14px;color:#333;line-height:1.6;">
                {article["summary"].replace("```", "").strip()}
              </td>
            </tr>

            <tr>
              <td style="padding-bottom:20px;">
                <a href="{article["url"]}" 
                   style="color:#1a73e8;text-decoration:none;font-size:14px;">
                  Read more →
                </a>
              </td>
            </tr>

            <tr>
              <td style="border-bottom:1px solid #e0e0e0;"></td>
            </tr>
            """

        return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Daily AI News Digest</title>
</head>
<body style="margin:0;padding:0;background-color:#f6f6f6;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr>
      <td align="center">
        <table width="600" cellpadding="0" cellspacing="0" 
               style="background:#ffffff;padding:20px;font-family:Arial,Helvetica,sans-serif;">

          <!-- Header -->
          <tr>
            <td style="padding-bottom:10px;">
              <h2 style="margin:0;color:#000;">
                Daily AI News Digest – {today}
              </h2>
            </td>
          </tr>

          <tr>
            <td style="border-bottom:1px solid #e0e0e0;padding-bottom:10px;"></td>
          </tr>

          <!-- Greeting -->
          <tr>
            <td style="padding-top:20px;font-size:14px;color:#333;">
              Hey there, here is your daily digest of AI news for {today}.
            </td>
          </tr>

          <!-- Overview -->
          <tr>
            <td style="padding-top:15px;font-size:14px;color:#333;line-height:1.6;">
              {overview}
            </td>
          </tr>

          <tr>
            <td style="padding-top:20px;border-bottom:1px solid #e0e0e0;"></td>
          </tr>

          <!-- Articles -->
          {articles_html}

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""
