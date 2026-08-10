<template>

<div>


<nav class="navbar navbar-expand-lg bg-white border-bottom">

<div class="container">


<router-link
to="/admin/dashboard"
class="navbar-brand fw-bold text-success"
>
TMA Admin
</router-link>



<div class="d-flex gap-2">


<router-link
to="/admin/dashboard"
class="btn btn-outline-primary btn-sm"
>
Dashboard
</router-link>



<router-link
to="/admin/users"
class="btn btn-outline-success btn-sm"
>
Users
</router-link>



<router-link
to="/admin/staff"
class="btn btn-outline-success btn-sm"
>
Trek Staff
</router-link>



<router-link
to="/admin/treks"
class="btn btn-outline-success btn-sm"
>
Treks
</router-link>



<button
class="btn btn-outline-danger btn-sm"
@click="logout"
>
Logout
</button>


</div>


</div>

</nav>





<div class="container py-4">


<h2>
All Bookings
</h2>



<div
v-if="loading"
class="alert alert-info"
>

Loading bookings...

</div>



<div
v-if="errorMessage"
class="alert alert-danger"
>

{{errorMessage}}

</div>



<table
v-if="bookings.length>0"
class="table table-bordered mt-4">


<thead>

<tr>

<th>Trekker</th>

<th>Email</th>

<th>Trek</th>

<th>Date</th>

<th>Status</th>


</tr>

</thead>



<tbody>


<tr
v-for="booking in bookings"
:key="booking.id"
>


<td>
{{booking.trekker}}
</td>


<td>
{{booking.email}}
</td>


<td>
{{booking.trek}}
</td>


<td>
{{booking.booking_date}}
</td>


<td>
{{booking.status}}
</td>


</tr>


</tbody>


</table>



<div
v-if="bookings.length===0 && !loading"
class="alert alert-light border"
>

No bookings found.

</div>



</div>



</div>


</template>





<script>


import api from "../services/api";


export default{


name:"AdminBookingsView",



data(){


return{


bookings:[],
loading:false,
errorMessage:""


}


},



created(){


this.loadBookings();


},



methods:{



async loadBookings(){


try{


this.loading=true;


const response =
await api.get("/admin/bookings");



this.bookings =
response.data.bookings;


}


catch(error){


console.log(error);


this.errorMessage =
"Unable to load bookings";


}


finally{


this.loading=false;


}


},




logout(){


localStorage.removeItem("access_token");

localStorage.removeItem("current_user");


this.$router.push("/login");


}



}


}



</script>