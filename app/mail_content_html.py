def add_email_variables(name,code,logo_url):
    
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Email Verification</title>
</head>
<body style="margin: 0; padding: 0;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f6f6f6;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" border="0" style="max-width: 600px; background: #ffffff; border: 1px solid #dddddd;">
                    <tr>
                        <td style="padding: 20px; text-align: center;">
                            <img src="{logo_url}" alt="Company Logo" style="max-width: 150px; height: auto;">
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 20px; font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">
                            <p>Hello {name},</p>
                            <p>Thank you for registering with us. To complete your registration, please use the following verification code:</p>
                            <div style="font-size: 24px; font-weight: bold; color: #007bff; padding: 10px; display: inline-block;">
                                {code}
                            </div>
                            <p>This code is valid for the next 15 minutes. If you did not request this verification code, please ignore this email.</p>
                            <p>Best regards,<br>Dubai Design Advertisements Website Team</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 20px; font-family: Arial, sans-serif; font-size: 12px; color: #888;">
                            <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td style="vertical-align: top;">
                                        <p>Dubai Design Advertisements, Inc.<br>
                                        دوار يحيى عياش، مدينة جنين، فلسطين<br>
                                        Email: <a href="mailto:sabrisabbh88@gmail.com" style="color: #007bff; text-decoration: none;">sabrisabbh88@gmail.com</a><br>
                                        Tel: <a href="tel:+970598701440" style="color: #007bff; text-decoration: none;">+970598701440</a><br>
                                        Website: <a href="https://Dubaidesignadv.pythonanywhere.com/" style="color: #007bff; text-decoration: none;">https://Dubaidesignadv.pythonanywhere.com</a><br>
                                        &copy; 2025 Dubai Design Advertisements, Inc. All rights reserved.</p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
    """
    return html_content


def Password_Reset_email_content(name,code,logo_url):
    
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Email Verification</title>
</head>
<body style="margin: 0; padding: 0;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f6f6f6;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" border="0" style="max-width: 600px; background: #ffffff; border: 1px solid #dddddd;">
                    <tr>
                        <td style="padding: 20px; text-align: center;">
                            <img src="{logo_url}" alt="Company Logo" style="max-width: 150px; height: auto;">
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 20px; font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">
                            <p>Hello {name},
                            <p>We received a request to reset your Dubai Design Advertisements password.<br>Please use the following password reset code:</p>

                            <div style="font-size: 24px; font-weight: bold; color: #007bff; padding: 10px; display: inline-block;">
                                {code}
                            </div>
                            <p>This code is valid for the next 15 minutes. If you did not request this verification code, please ignore this email.</p>
                            <p>Best regards,<br>Dubai Design Advertisements Website Team</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 20px; font-family: Arial, sans-serif; font-size: 12px; color: #888;">
                            <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td style="vertical-align: top;">
                                        <p>Dubai Design Advertisements, Inc.<br>
                                        دوار يحيى عياش، مدينة جنين، فلسطين<br>
                                        Email: <a href="mailto:sabrisabbh88@gmail.com" style="color: #007bff; text-decoration: none;">sabrisabbh88@gmail.com</a><br>
                                        Tel: <a href="tel:+970598701440" style="color: #007bff; text-decoration: none;">+970598701440</a><br>
                                        Website: <a href="https://Dubaidesignadv.pythonanywhere.com/" style="color: #007bff; text-decoration: none;">https://Dubaidesignadv.pythonanywhere.com</a><br>
                                        &copy; 2025 Dubai Design Advertisements, Inc. All rights reserved.</p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
    """
    return html_content



def add_email_footer():
    html_footer=""" <table width="600" cellpadding="0" cellspacing="0" border="0" style="max-width: 600px; background: #ffffff; border: 1px solid #dddddd;">
                    <tr>
                        <td style="padding: 20px; font-family: Arial, sans-serif; font-size: 12px; color: #888;">
                            <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td style="vertical-align: top;">
                                        <p>Dubai Design Advertisements, Inc.<br>
                                       دوار يحيى عياش، مدينة جنين، فلسطين<br>
                                        Email: <a href="mailto:sabrisabbh88@gmail.com" style="color: #007bff; text-decoration: none;">sabrisabbh88@gmail.com</a><br>
                                        Tel: <a href="tel:+970598701440" style="color: #007bff; text-decoration: none;">+970598701440</a><br>
                                        Website: <a href="https://Dubaidesignadv.pythonanywhere.com/" style="color: #007bff; text-decoration: none;">https://Dubaidesignadv.pythonanywhere.com</a><br>
                                        &copy; 2025 Dubai Design Advertisements, Inc. All rights reserved.</p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            """
    return html_footer

encoded_logo='data:image/png;base64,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'