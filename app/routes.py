import os,re,uuid,sqlite3,traceback,base64,logging,random
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, abort,render_template_string,current_app,send_from_directory
from .models import User, Device, Image, Feature, Subscriber, View, Company, Category, News, Logos,Admin_Code
from .extensions import mail, db
from flask_mail import Message
from .utils import allowed_file, UPLOAD_FOLDER, admin_secret_key
from werkzeug.utils import secure_filename
from collections import OrderedDict
from flask_bcrypt import Bcrypt
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_
from .mail_content_html import add_email_variables,encoded_logo,add_email_footer,Password_Reset_email_content
from PIL import Image as PILImage
from functools import wraps
main = Blueprint('main', __name__)


# Email regex pattern
email_pattern = re.compile(r'^[\w\.-]+@[\w\.-]+\.\w+$')

# Password regex pattern (example: at least 8 characters, 1 uppercase, 1 lowercase, 1 digit)
password_pattern = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,}$')

bcrypt = Bcrypt()

def generate_verification_code():
    return str(random.randint(1000, 9999))

def company_exists(name):
    try:
        exists = db.session.query(db.exists().where(Company.name == name)).scalar()
        return exists
    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"An error occurred: {str(e)}")
        return None
def category_exists(name):
    try:
        exists = db.session.query(db.exists().where(Category.name == name)).scalar()
        return exists
    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"An error occurred: {str(e)}")
        return None
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'admin':
            return redirect("/")
        return f(*args, **kwargs)
    return decorated_function


@main.route("/", methods=["GET", "POST"])
def home():
    meta = {
        'title': 'Dubai Design || Home',
        'description': 'Dubai Design Advertisements brings together innovative design expertise and cutting edge fabrication technology, coupled with professional installation services and premium materials to deliver comprehensive advertising solutions tailored to elevate your brands visual presence and meet your organizations unique marketing requirements.',
        'keywords': 'Street banners and displays,Building signage and facades,Shop front banners and displays,Mall advertising installations,cnc,acrylic,pvc, alcobond',
        'author': 'Dubai Design Advertisements',
        'image': 'https://yoursite.com/image.jpg',
        'url': 'https://yoursite.com'
    }
    views = View.get_by_id(1)
    if views is None:
        views = View.create(views_count=1)
    else:
        views.update(views_count=views.views_count + 1)
    devices = Device.get_all()
    news=News.get_all()
    companies=Company.get_all()
    popular=Device.query.filter_by(is_popular=True)
    if request.method == "POST" and request.is_json:
        page = request.json.get("page", 1)
    else:
        page = request.args.get("page", 1, type=int)
    page = int(page)
    items_per_page = 8
    devices = Device.get_all()
    
    total_items = len(devices)
    total_pages = (total_items + items_per_page - 1) // items_per_page
    start_index = (page - 1) * items_per_page
    end_index = start_index + items_per_page
    paginated_items = devices[start_index:end_index]
    
    all_products = [
        {
            'name': device.name,
            'image': device.images[0].filename if device.images and len(list(device.images)) > 0 else 'default.png',
            'id': device.id,
            'company_id':device.company.id,
            'company_name':device.company.name,
        }
        for device in paginated_items
    ]
    
    if request.method == "POST" and request.is_json:
        return jsonify({
            'items': all_products,
            'total_pages': total_pages,
            'current_page': page
        })
    
    return render_template("home.html", items=all_products, page=page, total_pages=total_pages,news=news,companies=companies,devices=devices,meta=meta,popular=popular)



@main.route("/signup",methods=['POST','GET'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = 'user'

        if User.exists(email=email):
            flash('Email already registered', 'danger')
            return redirect('/signup')
        
        if not email or not password:
            flash('Email and password are required', 'danger')
            return redirect('/signup')

        if not email_pattern.match(email):
            flash('Invalid email format', 'danger')
            return redirect('/signup')

        if not password_pattern.match(password):
            flash('Invalid password format. Password must be at least 8 characters long, contain at least one uppercase letter, one lowercase letter, and one digit.', 'danger')
            return redirect('/signup')
        
        session['name'] = name
        session['email'] = email
        session['password'] = password
        session['role'] = role
        
        code = generate_verification_code()
        session['code'] = code
        logo_url = url_for('main.logo', _external=True)
        msg = Message(
        subject='Email Verification',
        recipients=[email],  # List of recipients
        html=add_email_variables(name,code,logo_url)
        ) 
        try:
            mail.send(msg)
            return redirect('/verify_email')
        except Exception as e:
            flash('Error sending verification email', 'danger')
            return redirect('/signup')
    else:
        companies=Company.get_all()
        return render_template("user_signup.html",companies=companies)

@main.route("/admin_signup",methods=['POST','GET'])
def admin_signup():
    if request.method=='POST':
        name=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]
        admin_code=request.form["admin_code"]
        role='admin'
        if User.exists(email=email):
            flash('Email already registered', 'danger')
            return redirect('/admin_signup')
        if not email or not password:
            flash('Email and password are required', 'danger')
            return redirect('/admin_signup')
        if not email_pattern.match(email):
            flash('Invalid email format', 'danger')
            return redirect('/admin_signup')
        if not password_pattern.match(password):
            flash('Invalid password format. Password must be at least 8 characters long, contain at least one uppercase letter, one lowercase letter, and one digit.', 'danger')
            return redirect('/admin_signup')
        if admin_secret_key!=admin_code:
            flash('Incorrect Admin Code', 'danger')
            return redirect('/admin_signup')
        session['name']=name
        session['email']=email
        session['password']=password
        session['role']=role
        logo_url = url_for('main.logo', _external=True)
        code=generate_verification_code()
        session['code']=code
        msg = Message(
        subject='Email Verification',
        recipients=[email],  # List of recipients
        html=f"""
        <html>
            <body style="max-width: 600px; margin: 0 auto; font-family: Arial, sans-serif; text-align: left;">
                <p>Hello {name},</p>
                <p>Thank you for registering with us. To complete your registration, please use the following verification code:</p>
                <h2 style="color: #007bff;">{code}</h2>
                <p>This code is valid for the next 15 minutes. If you did not request this verification code, please ignore this email.</p>
                <p>Best regards,</p>
                <p>Dubai Design Team</p>
                <footer style="background-color: #f0f0f0; padding: 2px; text-align: left;>
                    <table>
                        <tr>
                                    <td style="vertical-align: top;">
                                        <p>Dubai Design Advertisements, Inc.<br>
                                        دوار يحيى عياش، مدينة جنين، فلسطين<br>
                                        Email: <a href="mailto:sabrisabbh88@gmail.com" style="color: #007bff; text-decoration: none;">sabrisabbh88@gmail.com</a><br>
                                        Tel: <a href="tel:+970598701440" style="color: #007bff; text-decoration: none;">0598701440</a><br>
                                        Website: <a href="https://Dubaidesignadv.pythonanywhere.com/" style="color: #007bff; text-decoration: none;">https://armaadvertisements.pythonanywhere.com</a><br>
                                        &copy; 2025 Dubai Design Advertisements, Inc. All rights reserved.</p>
                                    </td>
                        </tr>
                    </table>
                </footer>
            </body>
        </html>
        """
        ) 
        try:
            mail.send(msg)
            return redirect ('/verify_email')
        except Exception as e:
            print('mail error')
            print(e)
            return redirect('/admin_signup')
    else:
        admin_code=Admin_Code.get_all()
        companies=Company.get_all()
        if len(admin_code) > 0:
            status=1
        else:
            status=0
        return render_template("admin_signup.html",companies=companies,status=status)

@main.route('/send-email', methods=['GET', 'POST'])
@admin_required
def send_mails():
    if request.method == 'POST':
        select_receiver=request.form.get('select_receiver')
        if select_receiver=='all':
            users = User.query.all()
            subscribers = Subscriber.query.all()
            user_emails = [user.email for user in users]
            subscriber_emails = [subscriber.email for subscriber in subscribers]
            # Combine both lists
            recipients = user_emails + subscriber_emails
        elif select_receiver=='users':
            users = User.query.all()
            user_emails = [user.email for user in users]
            recipients=user_emails
        elif select_receiver=='subscribers':
            subscribers = Subscriber.query.all()
            subscriber_emails = [subscriber.email for subscriber in subscribers]
            recipients=subscriber_emails
        email_subject = request.form['email-subject']
        email_content = request.form['email-content']
        # Handle file upload
        file_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Ensure the upload folder exists
                full_upload_path = os.path.join(current_app.root_path, UPLOAD_FOLDER)
                if not os.path.exists(full_upload_path):
                    os.makedirs(full_upload_path)
                file_path = os.path.join(full_upload_path, filename)
                file.save(file_path)
                print(f"File saved at: {file_path}")
        try:
            msg = Message(subject=email_subject,
                          recipients=recipients)
            # Create email content
            email_template = """
                <!DOCTYPE html>
                <html lang="en">
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <title>{{ subject }}</title>
                </head>
                <body>
                                <div style="max-width: 600px; margin: 0 auto; font-family: Arial, sans-serif;">
                <header style="text-align: center; padding: 20px;margin: 0 auto;">
                <img src="{logo_url}" alt="Company Logo" style="max-width: 200px;">
                </header>
                <main style="padding: 20px;">
                <p>{{ content | safe }}</p>
                {% if image_path %}
                <img src="{{ image_path }}" alt="Product Image" style="max-width: 100%; max-height: 400px; object-fit: contain;">
                {% endif %}
                </main>
                <footer style="background-color: #f0f0f0; padding: 2px; text-align: left;">
                <table>
                    <tr>
                                    <td style="vertical-align: top;">
                                        <p>Dubai Design Advertisements, Inc.<br>
                                       دوار يحيى عياش، مدينة جنين، فلسطين<br>
                                        Email: <a href="mailto:sabrisabbh88@gmail.com" style="color: #007bff; text-decoration: none;">sabrisabbh88@gmail.com</a><br>
                                        Tel: <a href="tel:+970598701440" style="color: #007bff; text-decoration: none;">0598701440</a><br>
                                        Website: <a href="https://Dubaidesignadv.pythonanywhere.com/" style="color: #007bff; text-decoration: none;">https://armaadvertisements.pythonanywhere.com</a><br>
                                        &copy; 2025 Dubai Design Advertisements, Inc. All rights reserved.</p>
                                    </td>
                    </tr>
                </table>
                </footer>
                </div>
                </body>
                </html>
                            """                  
            # If there's an uploaded image, prepare it for embedding
            image_data_uri = None
            if file_path:
                with open(file_path, 'rb') as img:
                    img_data = img.read()
                    img_base64 = base64.b64encode(img_data).decode()
                    image_data_uri = f'data:image/png;base64,{img_base64}'
            # Render the email content
            email_content = render_template_string(email_template, 
                                               subject=email_subject, 
                                               content=email_content, 
                                               image_path=image_data_uri,
                                               encoded_logo=encoded_logo)
            msg.html = email_content
            mail.send(msg)
            flash('Email sent successfully!', 'success')
        except Exception as e:
            flash(f'An error occurred: {str(e)}', 'error')
            logging.error(f"Email sending error: {str(e)}")
            logging.error(traceback.format_exc())
        return redirect('/send-email')
    else:
        subscribers=Subscriber.get_all()                          
        companies=Company.get_all()
        users=User.get_users_by_role()
        return render_template('send_mails.html',subscribers=subscribers,companies=companies,users=users)
@main.route("/verify_email", methods=['POST', 'GET'])
def verify_email():
    if request.method == 'POST':
        if session['code'] == request.form["verify_code"]:
            user = User.create(
                name=session['name'],
                email=session['email'],
                password=session['password'],
                role=session['role']
            )
            if user:
                if user.role=='admin':
                    flash('Your account has been created! You can now log in', 'success')
                    return redirect("/admin")
                else:
                    flash('Your account has been created! You can now log in', 'success')
                    return redirect("/login")
            else:
                flash('Error creating account', 'danger')
                return redirect('/signup')
        else:
            flash('Incorrect Code', 'danger')
            return redirect('/verify_email')
    else:
        return render_template("email_verfication.html")

@main.route("/add_item", methods=['POST', 'GET'])
@admin_required
def add_item():
    if request.method == 'POST':
        company = Company.get_by_name(request.form['company']) or Company.create(name=request.form['company'])
        category = Category.get_by_name(request.form['category']) or Category.create(name=request.form['category'])

        device = Device.create(
            name=request.form['device_name'],
            description=request.form['description'],
            category_id=category.id,
            company_id=company.id
        )

        if device:
            # Handle image uploads
            if 'device_images' in request.files:
                files = request.files.getlist('device_images')
                for file in files:
                    if file and allowed_file(file.filename):
                        unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                        file.save(os.path.join(UPLOAD_FOLDER, unique_filename))
                        Image.create(filename=unique_filename, device_id=device.id)

            # Handle features
            feature_names = request.form.getlist('feature_name')
            feature_values = request.form.getlist('feature_value')
            for name, value in zip(feature_names, feature_values):
                Feature.create(name=name, value=value, device_id=device.id)

            flash('Device added successfully!', 'success')
        else:
            flash('Error adding device', 'danger')
        
        return redirect('/manage_products')
    
    if session.get('role') == 'admin':
        companies = Company.get_all()
        categories = Category.get_all()
        features = Feature.get_all()
        unique_features = list(OrderedDict((feature.name, feature) for feature in features).values())
        return render_template("add_item.html", companies=companies, categories=categories, features=unique_features)
    


@main.route("/login", methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email and password are required!', 'danger')
            return redirect('/login')

        user = User.get_by_email(email)

        if user and user.check_password(password):
            session['user_name'] = user.name
            session['user_id'] = user.id
            session['role'] = user.role
            flash('Login successful', 'success')
            return redirect('/')
        else:
            flash('Login Unsuccessful. Please check your email and password.', 'danger')
            return redirect('/login')
    else:  
        companies=Company.get_all()
        return render_template("user_login.html",companies=companies)


@main.route("/admin", methods=['POST', 'GET'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email and password are required!', 'danger')
            return redirect('/admin')

        user = User.get_by_email(email)

        if user and user.check_password(password) and user.role == 'admin':
            session['user_name'] = user.name
            session['user_id'] = user.id
            session['role'] = user.role
            flash('Login successful', 'success')
            return redirect('/admin-dashboard')
        else:
            flash('Login Unsuccessful. Please check your email and password.', 'danger')
            return redirect('/admin')
    else:
        companies=Company.get_all()
        return render_template("admin_login.html",companies=companies)


@main.route("/admin-dashboard")
@admin_required
def admin_dashboard():
    admin=User.get_by_id(session['user_id'])
    views = View.get_by_id(1)
    user_count=len(User.get_all())
    subscriber_count=len(Subscriber.get_all())
    companies=Company.get_all()
    return render_template("dashboard.html", views=views,admin=admin,user_count=user_count,subscriber_count=subscriber_count,companies=companies)
        
@main.route("/company_profile")
def company_profile():
    logos=Logos.get_all()
    companies = Company.get_all()
    return render_template("company_profile.html",logos=logos,companies=companies)


@main.route("/product/<int:product_id>")
def product(product_id):
    try:
        companies = Company.get_all()
        this_product = Device.get_by_id(product_id)
        
        if not this_product:
            current_app.logger.warning(f"Product with ID {product_id} not found.")
            abort(404)  # Product not found
        
        similar_products = Device.query.filter_by(category_id=this_product.category_id).all()
        # Process images
        product_images = []
        thumbnail_images = []
        for image in this_product.images:  # Limit to 5 images
            filename = image.filename
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            
            main_image_path = os.path.join(UPLOAD_FOLDER, f"main_{filename}")
            thumb_image_path = os.path.join(UPLOAD_FOLDER, f"thumb_{filename}")
            
            if os.path.exists(file_path):
                # Check if main image already exists
                if not os.path.exists(main_image_path):
                    with PILImage.open(file_path) as img:
                        img.thumbnail((800, 800))  # Adjust size as needed
                        img.save(main_image_path)
                product_images.append(f"main_{filename}")
                
                # Check if thumbnail already exists
                if not os.path.exists(thumb_image_path):
                    with PILImage.open(file_path) as img:
                        img.thumbnail((100, 100))  # Adjust size as needed
                        img.save(thumb_image_path)
                thumbnail_images.append(f"thumb_{filename}")
        
        product_info = {
            'name': this_product.name,
            'image': product_images[0] if product_images else 'default.png',
            'id': this_product.id,
            'images': product_images,
            'thumbnails': thumbnail_images
        }

        return render_template(
            "product.html",
            this_product=this_product,
            similar_product=similar_products,
            product_info=product_info,
            companies=companies
        )
    except Exception as e:
        current_app.logger.error(f"Error in product route: {str(e)}")
        abort(500)  # Internal server error
    return redirect('/')    
@main.route("/contact_us")
def contact_us():
    companies=Company.get_all()
    logos=Logos.get_all()
    return render_template("contact_us.html",logos=logos,companies=companies)

@main.route("/latest_news", methods=['POST', 'GET'])
@admin_required
def latest_news():
    if request.method == 'POST':
        file = request.files.get('news_images')  # Use request.files for file uploads
        if file and allowed_file(file.filename):  # Check filename instead of file
            unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
            file.save(os.path.join(UPLOAD_FOLDER, unique_filename))
            new_news = News(
                filename=unique_filename
            )
            db.session.add(new_news)
            db.session.commit()
            flash('News added successfully!', 'success')  # Success message
            return redirect('/latest_news')
        else:
            flash('Invalid file type or no file selected', 'danger')
            return redirect('/latest_news')
    else:
        companies=Company.get_all()
        news=News.get_all()
        return render_template("latest_news.html",news_banner=news,companies=companies)

@main.route('/latest-news/delete/<int:news_id>')
@admin_required
def delete_news(news_id):
    news = News.get_by_id(news_id)
    if news:
        # Construct the path to the uploaded file
        file_path = os.path.join(UPLOAD_FOLDER, news.filename)
        
        try:
            # Attempt to delete the file
            if os.path.exists(file_path):
                os.remove(file_path)  # Delete the file
                flash('File deleted successfully', 'success')
            else:
                flash('File not found', 'warning')

            # Delete the news entry from the database
            news.delete()
            flash('News deleted successfully', 'success')
            return redirect('/latest_news')

        except Exception as e:
            flash(f'Error deleting file: {e}', 'danger')
            return redirect('/latest_news')  # Redirect on error

    else:
        flash('News not found', 'danger')
        return redirect('/latest_news')
@main.route("/brand_list", methods=['POST', 'GET'])
@admin_required
def brand_list():
    if request.method == 'POST':
        file = request.files.get('brand_images')  # Use request.files for file uploads
        link=request.form.get('brand_link')
        if file and allowed_file(file.filename):  # Check filename instead of file
            unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
            file.save(os.path.join(UPLOAD_FOLDER, unique_filename))
            if link:
                new_brand = Logos(
                filename=unique_filename,
                link=link
            )
            else:
                new_brand = Logos(
                    filename=unique_filename
                )
            db.session.add(new_brand)
            db.session.commit()
            flash('News added successfully!', 'success')  # Success message
            return redirect('/brand_list')
        else:
            flash('Invalid file type or no file selected', 'danger')
            return redirect('/brand_list')
    else:
        companies=Company.get_all()
        new_brand=Logos.get_all()
        return render_template("brands_list.html",new_brand=new_brand,companies=companies)



@main.route('/brand-list/delete/<int:brand_id>')
@admin_required
def delete_brand(brand_id):
    brands = Logos.get_by_id(brand_id)
    if brands:
        # Construct the path to the uploaded file
        file_path = os.path.join(UPLOAD_FOLDER, brands.filename)
        try:
            # Attempt to delete the file
            if os.path.exists(file_path):
                os.remove(file_path)  # Delete the file
                flash('File deleted successfully', 'success')
            else:
                flash('File not found', 'warning')

            # Delete the news entry from the database
            brands.delete()
            flash('News deleted successfully', 'success')
            return redirect('/brand_list')

        except Exception as e:
            flash(f'Error deleting file: {e}', 'danger')
            return redirect('/brand_list')  # Redirect on error
    else:
        flash('News not found', 'danger')
        return redirect('/brand_list')





@main.route("/subscribe", methods=['POST', 'GET'])
def subscriber():
    email=request.form.get('email')
    new_subscriber=Subscriber(
        email=email
    )
    db.session.add(new_subscriber)
    db.session.commit()
    flash('Subscribed successfully', 'success')
    return redirect('/')    

@main.route("/subscribers_list")
@admin_required
def subscribers_list():
    companies=Company.get_all()
    subscribers=Subscriber.get_all()   
    return render_template("subscribers_list.html",subscribers=subscribers,companies=companies)

    
@main.route("/subscriber/delete/<int:subscriber_id>")
@admin_required
def delete_subscriber(subscriber_id):
    subscribers=Subscriber.get_by_id(subscriber_id)
    if subscribers:
        subscribers.delete()
        flash('User deleted successfully', 'success')
    else:
        flash('User not found', 'danger')
        return redirect('/subscribers_list')
    return redirect('/subscribers_list')


@main.route("/admin_forgot_password")
def admin_forgot_password():
    return render_template("admin_forgot_password.html")

@main.route("/manage_products")
@admin_required
def manage_products():
    companies=Company.get_all()
    product_item=Device.query.all()
    categories=Category.get_all()
    return render_template("manage_products.html",products=product_item,companies=companies,categories=categories)

    


@main.route("/users_list")
@admin_required
def users_list():
    companies=Company.get_all()
    users=User.get_all()
    return render_template("users_list.html",users=users,companies=companies)



@main.route('/delete_user/<int:user_id>')
@admin_required
def delete_user(user_id):
    user = User.get_by_id(user_id)
    if user:
        user.delete()
        flash('User deleted successfully', 'success')
    else:
        flash('User not found', 'danger')
    return redirect('/users_list')

@main.route('/search', methods=['GET'])
def search():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])

    try:
        results = Device.query.filter(Device.name.ilike(f'%{query}%')).all()
        result_data = []
        for device in results:
            # Get the first image for the device, if it exists
            first_image = device.images[0].filename if device.images else None
            # Construct the full image URL
            first_image_url = url_for('static', filename=f'uploads/{first_image}') if first_image else None
            result_data.append({'id':device.id,'name': device.name, 'image': first_image_url})

    except Exception as e:
        print(f"Error occurred: {e}")
        return jsonify({"error": str(e)}), 500

    return jsonify(result_data)

#  Product Compare Section

@main.route('/compare_product', methods=['GET'])
def compare_product():
    companies = Company.get_all()
    categories = Category.get_all()
    return render_template('compare_product.html', companies=companies, categories=categories)

@main.route('/get_categories', methods=['GET'])
def get_categories():
    company = request.args.get('company', 'all')
    if company == 'all':
        categories = Category.query.all()
    else:
        company_obj = Company.query.filter_by(name=company).first()
        
        categories = Category.query.join(Device).filter(Device.company_id == company_obj.id).distinct().all()
    
    return jsonify({'categories': [category.name for category in categories]})

@main.route('/get_products', methods=['GET'])
def get_products():
    company = request.args.get('company', 'all')
    category = request.args.get('category', 'all')

    query = Device.query
    
    if company != 'all':
        company_obj = Company.query.filter_by(name=company).first()
        query = query.filter(Device.company_id == company_obj.id)
    
    if category != 'all':
        category_obj = Category.query.filter_by(name=category).first()
        query = query.filter(Device.category_id == category_obj.id)
    
    products = query.all()
    
    return jsonify({'products': [{'id': product.id, 'name': product.name} for product in products]})

@main.route('/get_features', methods=['GET'])
def get_features():
    company_name = request.args.get('company')
    category_name = request.args.get('category')

    # Check if the company exists
    company = Company.query.filter_by(name=company_name).first()
    if not company:
        return jsonify([])  # Return an empty list if the company doesn't exist

    # Check if the category exists
    category = Category.query.filter_by(name=category_name).first()
    if not category:
        return jsonify([])  # Return an empty list if the category doesn't exist

    # Query to get all devices that belong to the found company and category
    devices = Device.query.filter_by(company_id=company.id, category_id=category.id).all()

    # Collect feature names from all devices
    feature_names = set()  # Using a set to automatically handle duplicates
    for device in devices:
        for feature in device.features:
            feature_names.add(feature.name)  # Add only the feature name

    # Convert the set back to a list
    final_feature_names = list(feature_names)

    return jsonify(final_feature_names)


@main.route('/get_products_advance', methods=['GET'])
def get_products_advance():
    company = request.args.get('company', 'all')
    category = request.args.get('category', 'all')
    search_query = request.args.get('q', '')

    query = Device.query

    if company != 'all':
        company_obj = Company.query.filter_by(name=company).first()
        if company_obj:
            query = query.filter(Device.company_id == company_obj.id)

    if category != 'all':
        category_obj = Category.query.filter_by(name=category).first()
        if category_obj:
            query = query.filter(Device.category_id == category_obj.id)

    if search_query:
        query = query.filter(Device.name.ilike(f'%{search_query}%'))

    products = query.limit(10).all()  # Limit to 10 suggestions

    result_data = [
        {
            'id': product.id,
            'name': product.name,
            'image': url_for('static', filename=f'uploads/{product.images.first().filename}') if product.images.first() else url_for('static', filename='uploads/default.png'),
        } 
        for product in products
    ]

    return jsonify(result_data)


@main.route('/get_product_image', methods=['GET'])
def get_product_image():
    product_id = request.args.get('product_id')
    product = Device.get_by_id(product_id)
    
    if product and product.images:
        image_url = url_for('static', filename=f'uploads/{product.images[0].filename}')
        return jsonify({'image_url': image_url, 'product_name': product.name})
    else:
        return jsonify({'error': 'Product or image not found'}), 404

@main.route('/compare_products', methods=['GET'])
def compare_products():
    try:
        product1_id = request.args.get('product1_id')
        product2_id = request.args.get('product2_id')
        
        logging.info(f"Comparing products with IDs: {product1_id} and {product2_id}")
        
        product1 = Device.get_by_id(product1_id)
        product2 = Device.get_by_id(product2_id)
        
        if not product1 or not product2:
            logging.warning(f"One or both products not found. Product1: {product1}, Product2: {product2}")
            return jsonify({'error': 'One or both products not found'}), 404
        
        specs1 = {spec.name: spec.value for spec in product1.features}
        specs2 = {spec.name: spec.value for spec in product2.features}
        
        all_specs = set(specs1.keys()) | set(specs2.keys())
        comparison = []
        
        for spec in all_specs:
            comparison.append({
                'name': spec,
                'value1': specs1.get(spec, 'N/A'),
                'value2': specs2.get(spec, 'N/A')
            })
        
        comparison_table_html = render_template_string("""
            <table class="table table-hover table-striped">
                <thead>
                    <tr class="table-header">
                        <th scope="col" class="fw-bold fs-5">Features</th>
                        <th scope="col" class="fw-bold fs-5">{{ product1.name }}</th>
                        <th scope="col" class="fw-bold fs-5">{{ product2.name }}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for spec in comparison %}
                    <tr class="section-header">
                        <td scope="row">{{ spec.name }}</td>
                        <td>{{ spec.value1 }}</td>
                        <td>{{ spec.value2 }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        """, comparison=comparison, product1=product1, product2=product2)
        
        return comparison_table_html
    except Exception as e:
        logging.error(f"Error in compare_products: {str(e)}")
        logging.error(traceback.format_exc())
        return jsonify({'error': 'An internal server error occurred'}), 500

# End Product Compare Section

@main.route('/delete_product/<int:product_id>')
@admin_required
def delete_product(product_id):
    product = Device.get_by_id(product_id)
    if product:
        product.delete()
        flash('Product deleted successfully', 'success')
    else:
        flash('Product not found', 'danger')
    return redirect('/manage_products')

@main.route('/edit_product/<int:product_id>', methods=['POST', 'GET'])
@admin_required
def edit_product(product_id):
    product = Device.get_by_id(product_id)
    if not product:
        flash('Product not found', 'danger')
        return redirect('/manage_products')
    if request.method == 'POST':
        company = Company.get_by_name(request.form['company']) or Company.create(name=request.form['company'])
        category = Category.get_by_name(request.form['category']) or Category.create(name=request.form['category'])
        product.update(
            name=request.form['device_name'],
            description=request.form['description'],
            category_id=category.id,
            company_id=company.id
        )
        # Handle image uploads
        if 'device_images' in request.files:
            files = request.files.getlist('device_images')
            for file in files:
                if file and allowed_file(file.filename):
                    unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                    file.save(os.path.join(UPLOAD_FOLDER, unique_filename))
                    Image.create(filename=unique_filename, device_id=product.id)
        # Handle features
        feature_names = request.form.getlist('feature_name')
        feature_values = request.form.getlist('feature_value')
        for name, value in zip(feature_names, feature_values):
            Feature.create(name=name, value=value, device_id=product.id)
        flash('Product updated successfully', 'success')
        return redirect(f"/edit_product/{product_id}")
    else:
        companies = Company.get_all()
        categories = Category.get_all()
        features = Feature.get_all()
        unique_features = list(OrderedDict((feature.name, feature) for feature in features).values())
        return render_template("edit_product.html", product_to_edit=product, companies=companies, categories=categories, features=unique_features)
        


@main.route("/manage_companies", methods=['POST', 'GET'])
@admin_required
def manage_companies():
    if request.method=='POST':
        name=request.form.get('name')
        logo = request.files.get('logo')  # Use request.files for file uploads
        if logo and allowed_file(logo.filename):  # Check filename instead of file
            unique_filename = f"{uuid.uuid4().hex}_{secure_filename(logo.filename)}"
            logo.save(os.path.join(UPLOAD_FOLDER, unique_filename))
            new_company = Company(
                name=name,
                logo=unique_filename
            )
            db.session.add(new_company)
            db.session.commit()
        else:
            new_company=Company.create(name=name)
        return redirect('/manage_companies')
    else:
        companies=Company.get_all()
        companies_list=Company.query.all()
        return render_template("company_list.html",companies_list=companies_list,companies=companies)


@main.route("/update_company/<int:company_id>", methods=['POST'])
@admin_required
def update_companies(company_id):
    company=Company.get_by_id(company_id)
    name=request.form.get('company_name')
    logo = request.files.get('logo')
    if name:
        company.update(name=name)
    if logo and allowed_file(logo.filename):  # Check filename instead of file
        unique_filename = f"{uuid.uuid4().hex}_{secure_filename(logo.filename)}"
        logo.save(os.path.join(UPLOAD_FOLDER, unique_filename))
        company.update(logo=unique_filename)
    return redirect('/manage_companies')

    
@main.route("/manage_catagories", methods=['POST', 'GET'])
@admin_required
def manage_catagories():
    if request.method=='POST':
        name=request.form.get('new_category')
        new_category=Category.create(
            name=name
        )
        return redirect('/manage_catagories')
    else:
        companies=Company.get_all()
        categories_list=Category.query.all()
        return render_template("catagory_list.html",categories_list=categories_list,companies=companies)


@main.route("/update_categories_name/<int:category_id>", methods=['POST'])
@admin_required
def update_catagories_name(category_id):
    name=request.form.get('category_name')
    if name:
        category=Category.get_by_id(category_id)
        category.update(name=name)
    return redirect('/manage_catagories')

    
@main.route("/manage_features")
@admin_required
def manage_features():
    companies=Company.get_all()
    features_list=Feature.query.all()
    return render_template("feature_list.html",features_list=features_list,companies=companies)

@main.route('/delete_company/<int:company_id>')
@admin_required
def delete_company(company_id):
    company_to_delete = Company.query.get(company_id)  # Querying the user by ID
    if company_to_delete is None:
        abort(404)  # User not found

    db.session.delete(company_to_delete)  # Delete the user
    db.session.commit()
    return redirect('/manage_companies')

@main.route('/delete_catagory/<int:catagory_id>')
@admin_required
def delete_catagory(catagory_id):
    catagory_to_delete = Category.query.get(catagory_id)  # Querying the user by ID
    if catagory_to_delete is None:
        abort(404)  # User not found

    db.session.delete(catagory_to_delete)  # Delete the user
    db.session.commit()
    return redirect('/manage_catagories')

@main.route('/delete_features/<int:feature_id>')
@admin_required
def delete_features(feature_id):
    feature_id_to_delete = Feature.query.get(feature_id)  # Querying the user by ID
    if feature_id_to_delete is None:
        abort(404)  # User not found

    db.session.delete(feature_id_to_delete)  # Delete the user
    db.session.commit()
    return redirect('/manage_features')

@main.route('/product_image/delete/<int:product_id>/<int:image_id>')
@admin_required
def delete_images(product_id,image_id):
    image_id_to_delete = Image.get_by_id(image_id)  # Querying the user by ID
    if image_id_to_delete is None:
        abort(404)  # User not found
    file_path = os.path.join(UPLOAD_FOLDER, image_id_to_delete.filename)
    try:
        # Attempt to delete the file
        if os.path.exists(file_path):
            os.remove(file_path)  # Delete the file
            flash('File deleted successfully', 'success')
        else:
            flash('File not found', 'warning')
        # Delete the Image entry from the database
        image_id_to_delete.delete()
        flash('Image deleted successfully', 'success')
        return redirect(f'/edit_product/{product_id}')
    except Exception as e:
        flash(f'Error deleting file: {e}', 'danger')
        return redirect(f'/edit_product/{product_id}')


@main.route('/product_feature/delete/<int:product_id>/<int:feature_id>')
@admin_required
def delete_feature(product_id,feature_id):
    feature_id_to_delete = Feature.get_by_id(feature_id)  # Querying the user by ID
    if feature_id_to_delete is None:
        abort(404)  # User not found
    # Delete the Feature entry from the database
    feature_id_to_delete.delete()
    flash('Feature deleted successfully', 'success')
    return redirect(f'/edit_product/{product_id}')



@main.route('/compare_this_product/compare/<int:product_id>')
def compare_this_product(product_id):
    this_product=Device.get_by_id(product_id)
    company=this_product.company
    category=this_product.category
    session['this_product']=this_product.name
    session['this_company']=company.name
    session['this_category']=category.name
    session['this_product_id']=this_product.id
    return redirect('/compare_product')

@main.route('/forget_password', methods=['POST', 'GET'])
def forget_password():
    if request.method=="POST":
        email=request.form.get('email')
        user=User.get_by_email(email)
        if user:
            session['user_id']=user.id
            email=user.email
            name=user.name
            code = generate_verification_code()
            session['code'] = code
            logo_url = url_for('main.logo', _external=True)
            msg = Message(
            subject='Email Verification',
            recipients=[email],  # List of recipients
            html=Password_Reset_email_content(name,code,logo_url)
            ) 
            try:
                mail.send(msg)
                return redirect('/verify_email_reset')
            except Exception as e:
                flash('Error sending verification email', 'danger')
                return redirect('/forget_password')
        else:
            flash('email address does not match ', 'danger')
            return redirect('/forget_password')  
    else:
        return render_template('forget_password_user.html')

@main.route("/verify_email_reset", methods=['POST', 'GET'])
def verify_email_reset():
    if request.method == 'POST':
        if session['code'] == request.form["verify_code"]:
            return redirect('/reset_password')
        else:
            flash('Incorrect Code', 'danger')
            return redirect('/verify_email_reset')
    return render_template("email_verfication_reset.html")


@main.route("/reset_password", methods=['POST', 'GET'])
def reset_password():
    if request.method == 'POST':
        user_id=session['user_id']
        user=User.get_by_id(user_id)
        new_password = request.form.get('password')
        confirm = request.form.get('confirm')
        if not new_password or not confirm:
            flash('Password and Confirm password are required', 'danger')
            return redirect('/reset_password')

        if not password_pattern.match(new_password):
            flash('Invalid password format. Password must be at least 8 characters long, contain at least one uppercase letter, one lowercase letter, and one digit.', 'danger')
            return redirect('/reset_password')

        if new_password==confirm:
            new_password=bcrypt.generate_password_hash(new_password).decode('utf-8')
            user.update(password=new_password)
            session.clear()
            flash('Password Changed successfully', 'success')
            return redirect('/')
        else:
            flash('Password Changed Faild', 'danger')
            return redirect('/reset_password')
    return render_template("reset_password.html")


@main.route('/search_results')
def search_results():
    company = request.args.get('company', 'all')
    category = request.args.get('category', 'all')
    keyword = request.args.get('keyword', '')

    query = Device.query

    if company != 'all':
        company_obj = Company.query.filter_by(name=company).first()
        if company_obj:
            query = query.filter(Device.company_id == company_obj.id)

    if category != 'all':
        category_obj = Category.query.filter_by(name=category).first()
        if category_obj:
            query = query.filter(Device.category_id == category_obj.id)

    if keyword:
        query = query.filter(or_(
            Device.name.ilike(f'%{keyword}%'),
            Device.description.ilike(f'%{keyword}%')
        ))

    products = query.all()

    return render_template('product_search_results.html', 
                           products=products, 
                           company=company, 
                           category=category, 
                           keyword=keyword)
@main.route("/generate_admin_code")
def generate_admin_code():
    code=Admin_Code.get_all()
    if len(code)>0:
        flash('Faild', 'info')
        return redirect("/")
    else:
        code=Admin_Code.create()
    flash('Admin Code Has Been Generated', 'info')
    return redirect("/admin_signup")

@main.route("/change_admin_code",methods=['POST', 'GET'])
@admin_required
def change_admin_code():
    if request.method == 'POST':
        code = Admin_Code.get_by_id(1)
        new_code = request.form.get('new_admin_code')
        old_code = request.form.get('current_admin_code')
        
        if not all([code, new_code, old_code]):
            flash('All fields are required', 'danger')
            return redirect(request.url)
        
        if old_code != code.adminCode:
            flash('Current admin code is incorrect', 'danger')
            return redirect(request.url)
        
        code.update(adminCode=new_code)
        flash('Admin Code Has Been Updated', 'info')
        return redirect("/")
    
    return render_template('change_admin_code.html')

@main.route("/toggle_product/<int:product_id>")
@admin_required
def toggle_product(product_id):
    product=Device.get_by_id(product_id)
    product.toggle_active()
    return redirect('/manage_products')

@main.route("/handle_logo_click/<int:company_id>")
def handle_logo_click(company_id):
    products=Device.query.filter_by(company_id=company_id)
    company=Company.get_by_id(company_id)
    return render_template('handle_logo_click.html',products=products,company=company)

@main.route('/logo.png')
def logo():
    return send_from_directory('static/uploads', 'logo.png')

@main.route("/logout")
def logout():
    session.clear()
    flash('You Have Been Logged out!', 'info')
    return redirect("/")